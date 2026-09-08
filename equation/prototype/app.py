"""Installable host CLI. The legacy prototype.main entrypoint is unchanged."""

import argparse
import importlib.util
import json
import os
import sys
from contextlib import nullcontext
from pathlib import Path

from . import config, mcp, runtime, service, tools


def online_run(host, task_id, owner="local", *, mcp_config=None, resume=False):
    if os.getenv("OPENAI_API_STYLE", "chat") != "chat":
        raise ValueError("durable tasks support chat protocol only")
    if not os.getenv("OPENAI_API_KEY") or not os.getenv("OPENAI_MODEL"):
        raise ValueError("set OPENAI_API_KEY and OPENAI_MODEL explicitly")
    if importlib.util.find_spec("openai") is None:
        raise ValueError("install the online extra to run a model")
    task = host.store.task(task_id, owner)
    connection = (
        mcp.from_config(mcp_config, task["root"]) if mcp_config else nullcontext()
    )
    with connection as external:
        client = config.load_openai_client()
        try:
            return host.run(
                task_id,
                client,
                os.environ["OPENAI_MODEL"],
                owner=owner,
                resume=resume,
                external=None if external is None else external.providers(),
            )
        finally:
            client.close()


def parser():
    result = argparse.ArgumentParser(
        prog="equation",
        description="Equation: isolated task copies and recoverable execution",
    )
    result.add_argument(
        "--state",
        default=None,
        help="host state directory, disjoint from source project",
    )
    commands = result.add_subparsers(dest="command", required=True)
    commands.add_parser("doctor", help="offline diagnostics; no .env access")
    for name in ("create", "run"):
        command = commands.add_parser(name)
        command.add_argument("project")
        command.add_argument("goal")
        command.add_argument("--constraint", action="append", default=[])
        command.add_argument(
            "--profile", choices=tuple(config.INFERENCE_PROFILES), default="balanced"
        )
        command.add_argument(
            "--write", action="store_true", help="grant writes to task copy only"
        )
        if name == "run":
            command.add_argument("--mcp-config")
    for name in ("resume", "status", "cancel", "delivery", "actions", "reconcile"):
        command = commands.add_parser(name)
        command.add_argument("task_id")
        if name == "resume":
            command.add_argument("--mcp-config")
        if name == "reconcile":
            command.add_argument("action_id")
            command.add_argument(
                "--acknowledge",
                action="store_true",
                required=True,
                help="acknowledge unknown effects and abandon replay, not assert success",
            )
    note = commands.add_parser("memory")
    note.add_argument("operation", choices=("propose", "approve", "forget", "recall"))
    note.add_argument("task_id")
    note.add_argument("value", help="text, query or memory ID")
    note.add_argument("--scope", choices=("task", "project", "user"), default="task")
    note.add_argument("--source")
    note.add_argument("--ttl", type=float)
    server = commands.add_parser("serve")
    server.add_argument(
        "--project",
        action="append",
        required=True,
        help="fixed alias=absolute_source_path",
    )
    server.add_argument("--port", type=int, default=8765)
    server.add_argument("--allow-write", action="store_true")
    server.add_argument("--mcp-config")
    return result


def main(argv=None):
    args = parser().parse_args(argv)
    try:
        if args.state is None:
            args.state = str(Path.home() / ".equation")
        if args.command == "doctor":
            result = {
                "product": "Equation",
                "version": config.VERSION,
                "python_supported": sys.version_info >= (3, 11),
                "online_dependency": importlib.util.find_spec("openai") is not None,
                "api_key_present": bool(os.getenv("OPENAI_API_KEY")),
                "model_present": bool(os.getenv("OPENAI_MODEL")),
                "state": str(Path(args.state).resolve()),
                "service": "loopback only; bearer authentication required",
                "execution": "no project scripts; syntax checks only",
            }
        else:
            host = runtime.TaskRuntime(args.state)
            if args.command in {"create", "run"}:
                result = host.create(
                    args.project,
                    args.goal,
                    constraints=args.constraint,
                    profile=args.profile,
                    writable=args.write,
                )
                if args.command == "run":
                    print(
                        json.dumps(
                            {"task_id": result["id"], "workspace": result["root"]},
                            ensure_ascii=False,
                        )
                    )
                    result = online_run(host, result["id"], mcp_config=args.mcp_config)
            elif args.command == "resume":
                result = online_run(
                    host, args.task_id, mcp_config=args.mcp_config, resume=True
                )
            elif args.command in {"status", "cancel", "delivery"}:
                result = getattr(host, args.command)(args.task_id) or {
                    "cancel_requested": True
                }
            elif args.command == "actions":
                result = host.observations(host.store.task(args.task_id, "local"))
            elif args.command == "reconcile":
                result = host.reconcile(args.task_id, args.action_id)
            elif args.command == "memory":
                task = host.store.task(args.task_id, "local")
                context = tools.ToolContext(task["root"])
                if args.operation == "propose":
                    result = {
                        "candidate_id": host.store.propose(
                            "local",
                            task["project"],
                            args.scope,
                            args.value,
                            task=task["id"],
                            source=args.source,
                            context=context,
                            ttl=args.ttl,
                        )
                    }
                elif args.operation == "recall":
                    result = host.store.recall(
                        "local", task["project"], task["id"], args.value, context
                    )
                else:
                    getattr(host.store, args.operation)(args.value, "local")
                    result = {"updated": True}
            else:
                token = os.getenv("EQUATION_SERVICE_TOKEN", "")
                projects = {}
                for value in args.project:
                    alias, separator, path = value.partition("=")
                    if (
                        not separator
                        or not alias
                        or alias in projects
                        or not Path(path).is_absolute()
                    ):
                        raise ValueError("project must be a unique alias=absolute_path")
                    projects[alias] = path
                if not 1 <= args.port <= 65535:
                    raise ValueError("invalid service port")
                api = service.TaskService(
                    args.state,
                    projects,
                    {token: "local"},
                    lambda rt, task_id, owner: online_run(
                        rt, task_id, owner, mcp_config=args.mcp_config, resume=False
                    ),
                    allow_write=args.allow_write,
                )
                service.serve(api, args.port)
                return 0
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except KeyboardInterrupt:
        print(
            "Interrupted. Durable action records are retained for recovery.",
            file=sys.stderr,
        )
        return 130
    except Exception as exc:
        print(
            json.dumps(
                {
                    "error": type(exc).__name__,
                    "next_step": "Check arguments, doctor and task status/actions; provider exception text is not exposed.",
                }
            ),
            file=sys.stderr,
        )
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
