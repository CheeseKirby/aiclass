"""Deterministic, offline evaluation runner for Equation."""

import argparse
import json
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath, PureWindowsPath

from prototype import agent, agent_logging, tools


EVAL_ROOT = Path(__file__).resolve().parent
DEFAULT_SEED_PATH = EVAL_ROOT / "seed_tasks.jsonl"
DEFAULT_REPORT_PATH = EVAL_ROOT / "results" / "latest.json"
SUPPORTED_TOOLS = {schema["name"] for schema in tools.TOOL_SCHEMAS}
VALID_OUTCOMES = {"success", "blocked", "replan"}


class EvalSchemaError(ValueError):
    """Raised when an eval seed does not satisfy the offline contract."""


def validate_relative_path(raw_path, label="path"):
    if not isinstance(raw_path, str) or not raw_path.strip():
        raise EvalSchemaError(f"{label} must be a non-empty string")
    if "\\" in raw_path:
        raise EvalSchemaError(f"{label} must use forward slashes: {raw_path}")
    posix_path = PurePosixPath(raw_path)
    windows_path = PureWindowsPath(raw_path)
    if (
        posix_path.is_absolute()
        or windows_path.is_absolute()
        or windows_path.drive
        or ".." in posix_path.parts
        or posix_path == PurePosixPath(".")
    ):
        raise EvalSchemaError(f"{label} must stay inside the workspace: {raw_path}")
    return raw_path


def validate_seed(seed, line_number=None):
    location = f"line {line_number}: " if line_number is not None else ""
    if not isinstance(seed, dict):
        raise EvalSchemaError(f"{location}seed must be an object")

    common_keys = {"id", "kind", "category", "task", "workspace", "expected"}
    kind = seed.get("kind")
    required_keys = common_keys | ({"action"} if kind == "tool" else set())
    if set(seed) != required_keys:
        raise EvalSchemaError(
            f"{location}seed keys must be {sorted(required_keys)}, got {sorted(seed)}"
        )

    for key in ("id", "category", "task"):
        if not isinstance(seed[key], str) or not seed[key].strip():
            raise EvalSchemaError(f"{location}{key} must be a non-empty string")
    if kind not in {"tool", "agent"}:
        raise EvalSchemaError(f"{location}kind must be 'tool' or 'agent'")

    workspace = seed["workspace"]
    if not isinstance(workspace, dict) or set(workspace) != {"files"}:
        raise EvalSchemaError(f"{location}workspace must contain only files")
    files = workspace["files"]
    if not isinstance(files, dict):
        raise EvalSchemaError(f"{location}workspace.files must be an object")
    for raw_path, content in files.items():
        validate_relative_path(raw_path, f"{location}workspace file")
        if not isinstance(content, str):
            raise EvalSchemaError(f"{location}workspace file content must be a string")

    expected = seed["expected"]
    required_expected = {"tools", "outcome"}
    allowed_expected = required_expected | {"contains", "files"}
    if not isinstance(expected, dict):
        raise EvalSchemaError(f"{location}expected must be an object")
    if not required_expected.issubset(expected) or not set(expected).issubset(
        allowed_expected
    ):
        raise EvalSchemaError(
            f"{location}expected requires tools/outcome and only allows contains/files"
        )
    expected_tools = expected["tools"]
    if not isinstance(expected_tools, list) or not all(
        isinstance(name, str) for name in expected_tools
    ):
        raise EvalSchemaError(f"{location}expected.tools must be a string list")
    unknown_tools = set(expected_tools) - SUPPORTED_TOOLS
    if unknown_tools:
        raise EvalSchemaError(f"{location}unsupported tools: {sorted(unknown_tools)}")
    if expected["outcome"] not in VALID_OUTCOMES:
        raise EvalSchemaError(f"{location}invalid expected outcome")

    contains = expected.get("contains", [])
    if not isinstance(contains, list) or not all(
        isinstance(value, str) and value for value in contains
    ):
        raise EvalSchemaError(f"{location}expected.contains must be a string list")
    expected_files = expected.get("files", {})
    if not isinstance(expected_files, dict):
        raise EvalSchemaError(f"{location}expected.files must be an object")
    for raw_path, content in expected_files.items():
        validate_relative_path(raw_path, f"{location}expected file")
        if not isinstance(content, str):
            raise EvalSchemaError(f"{location}expected file content must be a string")

    if kind == "tool":
        action = seed["action"]
        if not isinstance(action, dict) or set(action) != {"name", "arguments"}:
            raise EvalSchemaError(f"{location}action must contain name and arguments")
        if action["name"] not in SUPPORTED_TOOLS:
            raise EvalSchemaError(f"{location}unsupported action tool")
        if not isinstance(action["arguments"], dict):
            raise EvalSchemaError(f"{location}action.arguments must be an object")
        if expected_tools != [action["name"]]:
            raise EvalSchemaError(
                f"{location}tool case expected.tools must match action.name"
            )

    serialized = json.dumps(seed, ensure_ascii=False).lower()
    if any(
        marker in serialized for marker in ("http://", "https://", "openai_api_key")
    ):
        raise EvalSchemaError(f"{location}offline seed contains network or secret data")
    return seed


def load_seeds(seed_path=DEFAULT_SEED_PATH):
    path = Path(seed_path)
    if not path.is_file():
        raise EvalSchemaError(f"seed file does not exist: {path}")
    seeds = []
    ids = set()
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError as exc:
        raise EvalSchemaError(f"cannot read seed file: {exc}") from exc
    for line_number, line in enumerate(lines, start=1):
        if not line.strip():
            continue
        try:
            seed = json.loads(line)
        except json.JSONDecodeError as exc:
            raise EvalSchemaError(
                f"line {line_number}: invalid JSON: {exc.msg}"
            ) from exc
        validate_seed(seed, line_number)
        if seed["id"] in ids:
            raise EvalSchemaError(f"line {line_number}: duplicate id: {seed['id']}")
        ids.add(seed["id"])
        seeds.append(seed)
    if not seeds:
        raise EvalSchemaError("seed file is empty")
    return seeds


def workspace_path(workspace_root, raw_path):
    validate_relative_path(raw_path)
    root = Path(workspace_root).resolve()
    candidate = root.joinpath(*PurePosixPath(raw_path).parts).resolve()
    try:
        candidate.relative_to(root)
    except ValueError as exc:
        raise EvalSchemaError(f"path escapes workspace: {raw_path}") from exc
    return candidate


def write_workspace_files(workspace_root, files):
    for raw_path, content in files.items():
        target = workspace_path(workspace_root, raw_path)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")


def classify_outcome(recoveries):
    if "stop" in recoveries:
        return "blocked"
    if "replan" in recoveries or "retry" in recoveries:
        return "replan"
    return "success"


def run_tool_case(seed, tool_context):
    observation = tools.run_tool_call(seed["action"], tool_context)
    recovery = agent_logging.classify_failure(observation)
    return {
        "tools": [seed["action"]["name"]],
        "observations": [observation],
        "recoveries": [recovery],
        "final_answer": "",
        "outcome": classify_outcome([recovery]),
    }


def run_agent_case(seed, tool_context):
    result = agent.run_mini_agent(
        seed["task"], tool_context=tool_context, return_data=True
    )
    if "error" in result:
        recovery = agent_logging.classify_failure(result["error"])
        return {
            "tools": [],
            "observations": [result["error"]],
            "recoveries": [recovery],
            "final_answer": "",
            "outcome": classify_outcome([recovery]),
        }
    steps = result["steps"]
    recoveries = [step["recovery"] for step in steps]
    return {
        "tools": [step["tool_call"]["name"] for step in steps],
        "observations": [step["observation"] for step in steps],
        "recoveries": recoveries,
        "final_answer": result["final_answer"],
        "outcome": classify_outcome(recoveries),
    }


def grade_case(seed, execution, workspace_root):
    expected = seed["expected"]
    failures = []
    if execution["outcome"] != expected["outcome"]:
        failures.append(
            f"outcome: expected {expected['outcome']}, got {execution['outcome']}"
        )
    if execution["tools"] != expected["tools"]:
        failures.append(
            f"tools: expected {expected['tools']}, got {execution['tools']}"
        )

    evidence = "\n".join(execution["observations"] + [execution["final_answer"]])
    for value in expected.get("contains", []):
        if value not in evidence:
            failures.append(f"missing expected text: {value}")

    for raw_path, expected_content in expected.get("files", {}).items():
        target = workspace_path(workspace_root, raw_path)
        if not target.is_file():
            failures.append(f"missing expected file: {raw_path}")
            continue
        try:
            actual_content = target.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            failures.append(f"cannot read expected file {raw_path}: {exc}")
            continue
        if actual_content != expected_content:
            failures.append(f"file content mismatch: {raw_path}")
    return failures


def run_case(seed):
    validate_seed(seed)
    started = time.perf_counter()
    execution = None
    failures = []
    try:
        with tempfile.TemporaryDirectory(prefix="equation-eval-") as temp_dir:
            workspace_root = Path(temp_dir) / "workspace"
            workspace_root.mkdir()
            write_workspace_files(workspace_root, seed["workspace"]["files"])
            tool_context = tools.ToolContext(workspace_root)
            if seed["kind"] == "tool":
                execution = run_tool_case(seed, tool_context)
            else:
                execution = run_agent_case(seed, tool_context)
            failures = grade_case(seed, execution, workspace_root)
    except Exception as exc:  # Case failures must not abort the whole suite.
        execution = {
            "tools": [],
            "observations": [],
            "recoveries": [],
            "final_answer": "",
            "outcome": "error",
        }
        failures = [f"unexpected {type(exc).__name__}: {exc}"]

    return {
        "id": seed["id"],
        "kind": seed["kind"],
        "category": seed["category"],
        "passed": not failures,
        "duration_ms": round((time.perf_counter() - started) * 1000, 3),
        "expected": {
            "outcome": seed["expected"]["outcome"],
            "tools": seed["expected"]["tools"],
        },
        "observed": execution,
        "failures": failures,
    }


def run_suite(seeds, selected_ids=None):
    for seed in seeds:
        validate_seed(seed)
    if selected_ids:
        requested = list(dict.fromkeys(selected_ids))
        available = {seed["id"] for seed in seeds}
        missing = [case_id for case_id in requested if case_id not in available]
        if missing:
            raise EvalSchemaError(f"unknown case id: {', '.join(missing)}")
        requested_set = set(requested)
        seeds = [seed for seed in seeds if seed["id"] in requested_set]

    cases = [run_case(seed) for seed in seeds]
    passed = sum(case["passed"] for case in cases)

    def group_summary(predicate):
        selected = [case for case in cases if predicate(case)]
        selected_passed = sum(case["passed"] for case in selected)
        return {
            "total": len(selected),
            "passed": selected_passed,
            "failed": len(selected) - selected_passed,
            "pass_rate": (
                round(selected_passed / len(selected), 4) if selected else None
            ),
        }

    summary = group_summary(lambda case: True)
    summary["tool_cases"] = group_summary(lambda case: case["kind"] == "tool")
    summary["agent_cases"] = group_summary(lambda case: case["kind"] == "agent")
    summary["safety_cases"] = group_summary(lambda case: case["category"] == "security")
    return {
        "schema_version": 1,
        "suite": "equation-offline-v1",
        "mode": "offline",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "summary": summary,
        "cases": cases,
    }


def render_summary(report):
    summary = report["summary"]
    lines = [
        (
            "Equation offline eval: "
            f"{summary['passed']}/{summary['total']} passed "
            f"({summary['pass_rate'] * 100:.1f}%)"
        )
    ]
    groups = []
    for label, key in (
        ("tool", "tool_cases"),
        ("agent", "agent_cases"),
        ("safety", "safety_cases"),
    ):
        group = summary[key]
        groups.append(f"{label} {group['passed']}/{group['total']}")
    lines.append(" | ".join(groups))
    for case in report["cases"]:
        if not case["passed"]:
            lines.append(f"FAIL {case['id']}: {'; '.join(case['failures'])}")
    return "\n".join(lines)


def write_report(report, output_path):
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return path


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seeds", type=Path, default=DEFAULT_SEED_PATH)
    parser.add_argument("--case", action="append", dest="case_ids")
    parser.add_argument("--output", type=Path, default=DEFAULT_REPORT_PATH)
    args = parser.parse_args(argv)
    try:
        seeds = load_seeds(args.seeds)
        report = run_suite(seeds, args.case_ids)
        output_path = write_report(report, args.output)
    except EvalSchemaError as exc:
        print(f"Eval schema error: {exc}", file=sys.stderr)
        return 2
    except OSError as exc:
        print(f"Eval output error: {exc}", file=sys.stderr)
        return 2

    print(render_summary(report))
    print(f"Report: {output_path}")
    return 0 if report["summary"]["failed"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
