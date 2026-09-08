"""Scoped memory and durable task regression tests; temporary workspaces only."""

import hashlib
import json
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

from prototype import config, context, inference, memory, runtime, tools, verification
from test_inference import ScriptedClient, response, tool_call


class TaskFixture(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.source = self.base / "source"
        self.source.mkdir()
        (self.source / "main.py").write_bytes(b"value = 1\r\n")
        self.host = runtime.TaskRuntime(self.base / "host")
        self.created = self.host.create(
            self.source,
            "Update value",
            constraints=["Preserve the public interface"],
            writable=True,
        )
        self.task_id = self.created["id"]
        self.task = self.host.store.task(self.task_id, "local")
        self.context = tools.ToolContext(self.task["root"])

    def gateway(self):
        return runtime.ToolGateway(
            self.context, writable=True, store=self.host.store, task=self.task
        )

    def write_args(self, content="value = 2\n"):
        read = tools.execute_tool("read_file", {"path": "main.py"}, self.context)
        return {
            "path": "main.py",
            "content": content,
            "expected_version": read.evidence["version"],
        }

    def propose(self, scope="task", **kwargs):
        return self.host.store.propose(
            "local",
            self.task["project"],
            scope,
            "value definition",
            task=self.task_id,
            context=self.context,
            **kwargs
        )

    def recall(self, **kwargs):
        return self.host.store.recall(
            "local", self.task["project"], self.task_id, "value", self.context, **kwargs
        )


class MemoryTests(TaskFixture):
    def test_candidate_needs_explicit_approval(self):
        note = self.propose()
        self.assertEqual(self.recall(), [])
        self.host.store.approve(note, "local")
        self.assertEqual(self.recall()[0]["id"], note)

    def test_project_source_from_task_workspace(self):
        note = self.propose("project", source="main.py")
        self.host.store.approve(note, "local")
        result = self.recall()[0]
        self.assertEqual(result["scope"], "project")
        self.assertEqual(result["source"], "main.py")
        self.assertEqual(len(result["version"]), 64)

    def test_memory_survives_new_store_instance(self):
        note = self.propose()
        self.host.store.approve(note, "local")
        self.host = runtime.TaskRuntime(self.base / "host")
        self.assertEqual(self.recall()[0]["id"], note)

    def test_delete_and_approval_ownership(self):
        note = self.propose()
        with self.assertRaises(KeyError):
            self.host.store.approve(note, "other")
        self.host.store.approve(note, "local")
        self.host.store.forget(note, "other")
        self.assertEqual(len(self.recall()), 1)
        self.host.store.forget(note, "local")
        self.assertEqual(self.recall(), [])

    def test_file_change_invalidates_source(self):
        note = self.propose(source="main.py")
        self.host.store.approve(note, "local")
        (self.context.project_root / "main.py").write_text("changed", encoding="utf-8")
        self.assertEqual(self.recall(), [])
        with self.host.store.connection() as db:
            self.assertEqual(
                db.execute("SELECT status FROM notes WHERE id=?", (note,)).fetchone()[
                    0
                ],
                "stale",
            )

    def test_file_deletion_invalidates_source(self):
        note = self.propose(source="main.py")
        self.host.store.approve(note, "local")
        (self.context.project_root / "main.py").unlink()
        self.assertEqual(self.recall(), [])

    def test_expiry_invalidates_note(self):
        with patch.object(memory.time, "time", return_value=100):
            note = self.propose(ttl=2)
        self.host.store.approve(note, "local")
        with patch.object(memory.time, "time", return_value=103):
            self.assertEqual(self.recall(), [])

    def test_scope_separation(self):
        notes = {scope: self.propose(scope) for scope in ("task", "project", "user")}
        for note in notes.values():
            self.host.store.approve(note, "local")
        second = self.host.create(self.source, "Other task")
        second_task = self.host.store.task(second["id"], "local")
        results = self.host.store.recall(
            "local",
            self.task["project"],
            second["id"],
            "value",
            tools.ToolContext(second_task["root"]),
        )
        self.assertEqual({row["scope"] for row in results}, {"project", "user"})
        other_source = self.base / "other"
        other_source.mkdir()
        third = self.host.create(other_source, "Other project")
        third_task = self.host.store.task(third["id"], "local")
        results = self.host.store.recall(
            "local",
            third_task["project"],
            third["id"],
            "value",
            tools.ToolContext(third_task["root"]),
        )
        self.assertEqual({row["scope"] for row in results}, {"user"})

    def test_wrong_owner_or_context_rejected(self):
        with self.assertRaises(KeyError):
            self.host.store.recall(
                "other", self.task["project"], self.task_id, "value", self.context
            )
        with self.assertRaises(ValueError):
            self.host.store.recall(
                "local",
                self.task["project"],
                self.task_id,
                "value",
                tools.ToolContext(self.source),
            )
        with self.assertRaises(ValueError):
            self.host.store.propose(
                "local",
                "wrong",
                "project",
                "fact",
                source="main.py",
                context=self.context,
            )

    def test_sensitive_and_invalid_notes_rejected(self):
        for text in (
            "",
            "x" * 8001,
            "password=not-a-real-credential",
            "Bearer placeholder",
        ):
            with self.subTest(text=text[:30]), self.assertRaises(ValueError):
                self.host.store.propose("local", self.task["project"], "user", text)
        for ttl in (-1, True, float("nan"), float("inf")):
            with self.subTest(ttl=ttl), self.assertRaises(ValueError):
                self.propose(ttl=ttl)
        with self.assertRaises(ValueError):
            self.propose("user", source="main.py")

    def test_retrieval_has_raw_version_and_line_numbers(self):
        result = memory.retrieve_project("value", self.context)
        hit = result.evidence["sources"][0]
        self.assertEqual(hit["path"], "main.py")
        self.assertEqual(hit["version"], hashlib.sha256(b"value = 1\r\n").hexdigest())
        self.assertEqual(hit["lines"][0]["line"], 1)

    def test_retrieval_invalid_input_and_exclusions(self):
        (self.context.project_root / ".env").write_text(
            "value=hidden", encoding="utf-8"
        )
        result = memory.retrieve_project("value", self.context)
        self.assertNotIn(".env", [row["path"] for row in result.evidence["sources"]])
        for query, limit in (("", 8), (None, 8), ("value", 0), ("value", True)):
            self.assertEqual(
                memory.retrieve_project(query, self.context, limit).status, "error"
            )

    def test_retrieval_scan_is_bounded_without_materializing_iterator(self):
        path = self.context.project_root / "main.py"

        def candidates(*_):
            for _ in range(2001):
                yield path
            raise AssertionError("iterator consumed beyond scan budget")

        with patch.object(
            tools, "iter_project_files", side_effect=candidates
        ), patch.object(
            tools, "execute_tool", return_value=tools.ToolResult("no match")
        ):
            self.assertTrue(
                memory.retrieve_project("absent", self.context).evidence["scan_limited"]
            )

    def test_state_cannot_be_in_writable_root(self):
        with self.assertRaises(ValueError):
            self.host.store.outside(self.base)

    def test_unsupported_schema_rejected(self):
        with self.host.store.connection() as db:
            db.execute("PRAGMA user_version=999")
        with self.assertRaises(ValueError):
            memory.MemoryStore(self.host.store.directory)

    def test_constraints_survive_compaction(self):
        prefix = [
            {"role": "system", "content": "trusted policy"},
            {
                "role": "user",
                "content": self.task["goal"] + json.dumps(self.task["constraints"]),
            },
        ]
        messages = prefix + [
            {"role": "assistant", "content": "observation " * 2000},
            {"role": "assistant", "content": "recent"},
        ]
        compacted, info = context.compact_agent_messages(messages, max_chars=1500)
        self.assertTrue(info["compressed"])
        self.assertEqual(compacted[:2], prefix)


class DurableRuntimeTests(TaskFixture):
    def test_snapshot_preserves_raw_bytes_and_original(self):
        self.assertEqual(
            (self.context.project_root / "main.py").read_bytes(), b"value = 1\r\n"
        )
        self.gateway().execute("write_file", self.write_args())
        self.assertEqual((self.source / "main.py").read_bytes(), b"value = 1\r\n")
        delivery = self.host.delivery(self.task_id)
        self.assertEqual(delivery["changes"][0]["kind"], "modified")
        self.assertFalse(delivery["original_modified"])

    def test_task_workspaces_are_distinct(self):
        other = self.host.create(self.source, "Other task")
        self.assertNotEqual(other["root"], self.task["root"])
        self.gateway().execute("write_file", self.write_args())
        self.assertEqual(
            (Path(other["root"]) / "main.py").read_bytes(), b"value = 1\r\n"
        )

    def test_snapshot_records_oversized_omissions(self):
        (self.source / "large.txt").write_text("x" * 20001, encoding="utf-8")
        (self.source / ".env").write_text("not-real-secret", encoding="utf-8")
        task = self.host.create(self.source, "snapshot")
        delivery = self.host.delivery(task["id"])
        self.assertEqual(delivery["snapshot_omissions"][0]["path"], "large.txt")
        self.assertFalse((Path(task["root"]) / ".env").exists())

    def test_nested_source_and_state_rejected(self):
        for source in (self.base, self.context.project_root):
            with self.assertRaises(ValueError):
                self.host.create(source, "invalid")

    def test_task_lock_rejects_concurrent_claim_and_releases(self):
        with self.host.store.claim(self.task_id):
            with self.assertRaises(RuntimeError):
                with self.host.store.claim(self.task_id):
                    self.fail("concurrent claim")
        with self.host.store.claim(self.task_id):
            pass

    def test_readonly_gateway_denies_hidden_write(self):
        gateway = runtime.ToolGateway(self.context)
        self.assertNotIn(
            "write_file", [row["function"]["name"] for row in gateway.schemas()]
        )
        arguments = self.write_args()
        with patch.object(tools, "execute_tool") as execute:
            self.assertEqual(
                gateway.execute("write_file", arguments).error_code,
                "permission_denied",
            )
            execute.assert_not_called()

    def test_successful_action_is_not_replayed(self):
        args = self.write_args()
        self.assertEqual(self.gateway().execute("write_file", args).effects, "applied")
        with patch.object(tools, "execute_tool") as execute:
            self.assertEqual(
                self.gateway().execute("write_file", args).error_code,
                "action_already_recorded",
            )
            execute.assert_not_called()

    def test_intent_is_committed_before_write_and_contains_no_content(self):
        original = tools.execute_tool
        args = self.write_args()

        def check(name, arguments, *rest, **kwargs):
            with self.host.store.connection() as db:
                row = db.execute(
                    "SELECT * FROM actions WHERE task=?", (self.task_id,)
                ).fetchone()
            self.assertIsNone(row["result"])
            self.assertNotIn(args["content"], json.dumps(dict(row)))
            return original(name, arguments, *rest, **kwargs)

        with patch.object(tools, "execute_tool", side_effect=check):
            self.gateway().execute("write_file", args)

    def test_crash_before_or_after_write_requires_host_reconciliation(self):
        args = self.write_args()
        original = tools.execute_tool

        def crash(*pos, **kw):
            original(*pos, **kw)
            raise KeyboardInterrupt()

        with patch.object(tools, "execute_tool", side_effect=crash), self.assertRaises(
            KeyboardInterrupt
        ):
            self.gateway().execute("write_file", args)
        client = ScriptedClient(response())
        result = self.host.run(self.task_id, client, "fixture", resume=True)
        self.assertEqual(result["status"], "needs_reconciliation")
        self.assertEqual(client.requests, [])
        observation = self.host.reconcile(self.task_id, result["actions"][0]["id"])
        self.assertTrue(observation["unresolved"])
        self.assertEqual(
            self.gateway().execute("write_file", args).error_code,
            "action_already_recorded",
        )
        resumed = self.host.run(self.task_id, client, "fixture", resume=True)
        self.assertEqual(resumed["status"], "unverified")
        prompt = client.requests[0]["messages"][1]["content"]
        self.assertIn("Preserve the public interface", prompt)
        self.assertIn("host_acknowledged", prompt)

    def test_unknown_outcome_blocks_remaining_batch_and_resume(self):
        client = ScriptedClient(
            response(
                calls=[
                    tool_call("write_file", self.write_args()),
                    tool_call("list_files", {}, "second"),
                ]
            )
        )
        with patch.object(
            tools,
            "execute_tool",
            return_value=tools.ToolResult(
                "unknown", effects="unknown", recovery="stop"
            ),
        ):
            result = self.host.run(self.task_id, client, "fixture")
        self.assertEqual(result["stop_reason"], "tool_stopped")
        self.assertEqual(result["budget"]["tool_calls"], 1)
        self.assertEqual(
            self.host.run(self.task_id, ScriptedClient(), "fixture", resume=True)[
                "status"
            ],
            "needs_reconciliation",
        )

    def test_gateway_memory_and_retrieval_reach_model(self):
        note = self.propose()
        self.host.store.approve(note, "local")
        client = ScriptedClient(
            response(calls=[tool_call("recall_memory", {"query": "value"})]),
            response(calls=[tool_call("retrieve_project", {"query": "value"}, "find")]),
            response(),
        )
        result = self.host.run(self.task_id, client, "fixture")
        self.assertEqual(result["status"], "unverified")
        tool_messages = [
            m for m in client.requests[-1]["messages"] if m["role"] == "tool"
        ]
        self.assertIn(note, tool_messages[0]["content"])
        self.assertIn("main.py", tool_messages[1]["content"])

    def test_cumulative_budget_survives_interruption(self):
        def crash(_):
            raise KeyboardInterrupt()

        client = ScriptedClient(crash)
        with self.assertRaises(KeyboardInterrupt):
            self.host.run(self.task_id, client, "fixture")
        self.assertEqual(self.host.status(self.task_id)["budget"]["model_calls"], 1)
        result = self.host.run(
            self.task_id, ScriptedClient(response()), "fixture", resume=True
        )
        self.assertEqual(result["budget"]["model_calls"], 2)
        self.assertFalse(result["budget"]["usage_complete"])

    def test_expired_deadline_cannot_reset_on_resume(self):
        budget = inference.RunBudget(
            config.INFERENCE_PROFILES["balanced"].limits
        ).snapshot()
        self.host.store.update_task(
            self.task_id, "local", budget=budget, started=time.time() - 1000
        )
        client = ScriptedClient(response())
        result = self.host.run(self.task_id, client, "fixture", resume=True)
        self.assertEqual(result["stop_reason"], "time_budget")
        self.assertEqual(client.requests, [])

    def test_model_and_tool_budget_cannot_reset(self):
        budget = inference.RunBudget(
            config.INFERENCE_PROFILES["balanced"].limits
        ).snapshot()
        budget["model_calls"] = 12
        budget["tool_calls"] = 24
        self.host.store.update_task(self.task_id, "local", budget=budget)
        client = ScriptedClient(response())
        result = self.host.run(self.task_id, client, "fixture", resume=True)
        self.assertEqual(result["stop_reason"], "model_call_budget")
        self.assertEqual(result["budget"]["tool_calls"], 24)

    def test_cancel_at_action_boundary(self):
        def cancel(_):
            self.host.cancel(self.task_id)
            return response(calls=[tool_call("write_file", self.write_args())])

        result = self.host.run(self.task_id, ScriptedClient(cancel), "fixture")
        self.assertEqual(result["status"], "cancelled")
        self.assertEqual(result["budget"]["tool_calls"], 0)
        self.assertEqual(
            self.host.run(self.task_id, ScriptedClient(), "fixture")["status"],
            "cancelled",
        )

    def test_verified_multifile_delivery_and_completed_task_idempotence(self):
        args = self.write_args()
        client = ScriptedClient(
            response(
                calls=[
                    tool_call("write_file", args),
                    tool_call(
                        "write_file",
                        {
                            "path": "new.py",
                            "content": "ready = True\n",
                            "expected_version": "missing",
                        },
                        "new",
                    ),
                ]
            ),
            response(),
        )
        checker = verification.VerificationPlan(
            ("main.py", "new.py"),
            lambda files: (
                ()
                if files["main.py"] == "value = 2\n"
                and files["new.py"] == "ready = True\n"
                else ("wrong snapshot",)
            ),
        )
        result = self.host.run(
            self.task_id, client, "fixture", verification_plan=checker
        )
        self.assertEqual(result["status"], "verified")
        self.assertEqual(
            {row["kind"] for row in result["delivery"]["changes"]},
            {"added", "modified"},
        )
        again = ScriptedClient()
        self.assertEqual(self.host.run(self.task_id, again, "fixture"), result)
        self.assertEqual(again.requests, [])

    def test_persisted_result_excludes_raw_tool_arguments(self):
        client = ScriptedClient(
            response(calls=[tool_call("write_file", self.write_args())]), response()
        )
        self.host.run(self.task_id, client, "fixture")
        record = self.host.store.task(self.task_id, "local")
        self.assertNotIn("raw_arguments", json.dumps(record))
        self.assertNotIn("rounds", record["result"])

    def test_completed_verification_is_invalidated_by_later_change(self):
        checker = verification.VerificationPlan(("main.py",), lambda files: ())
        result = self.host.run(
            self.task_id,
            ScriptedClient(response()),
            "fixture",
            verification_plan=checker,
        )
        self.assertTrue(result["delivery"]["verification_current"])
        (self.context.project_root / "main.py").write_text("changed", encoding="utf-8")
        self.assertEqual(self.host.status(self.task_id)["status"], "stale_verification")
        self.assertFalse(self.host.delivery(self.task_id)["verification_current"])
        client = ScriptedClient()
        self.assertEqual(
            self.host.run(self.task_id, client, "fixture")["status"],
            "stale_verification",
        )
        self.assertEqual(client.requests, [])

    def test_crash_before_dispatch_records_unknown_intent(self):
        args = self.write_args()
        with patch.object(
            tools, "execute_tool", side_effect=RuntimeError("fixture crash")
        ), self.assertRaises(RuntimeError):
            self.gateway().execute("write_file", args)
        self.assertEqual(
            (self.context.project_root / "main.py").read_bytes(), b"value = 1\r\n"
        )
        result = self.host.run(self.task_id, ScriptedClient(), "fixture", resume=True)
        self.assertEqual(result["status"], "needs_reconciliation")

    def test_snapshot_and_task_metadata_commit_together(self):
        with self.host.store.connection() as db:
            snapshot = json.loads(
                db.execute(
                    "SELECT data FROM snapshots WHERE task=?", (self.task_id,)
                ).fetchone()[0]
            )
        self.assertEqual(
            snapshot["files"]["main.py"], hashlib.sha256(b"value = 1\r\n").hexdigest()
        )
