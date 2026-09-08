"""Host-owned acceptance checks over read-only text snapshots, not project execution."""

from dataclasses import dataclass
from types import MappingProxyType
from typing import Callable, Mapping

from . import tools


@dataclass(frozen=True)
class VerificationPlan:
    """Inject from trusted host code outside the writable workspace.

    check returns a tuple of failure descriptions; an empty tuple means pass.
    It must be bounded, side-effect-free and must not execute workspace code.
    This synchronous callback is trusted code, not a sandbox/plugin interface.
    """

    paths: tuple[str, ...]
    check: Callable[[Mapping[str, str]], tuple[str, ...]]
    name: str = "host_acceptance"

    def __post_init__(self):
        if (
            type(self.paths) is not tuple
            or not 1 <= len(self.paths) <= 16
            or any(not isinstance(path, str) or not path for path in self.paths)
            or len(set(self.paths)) != len(self.paths)
            or not callable(self.check)
            or not isinstance(self.name, str)
            or not 1 <= len(self.name) <= 100
        ):
            raise ValueError("invalid host verification plan")

    def run(self, tool_context):
        snapshots, versions = {}, {}
        for path in self.paths:
            result = tools.execute_tool("read_file", {"path": path}, tool_context)
            if result.status != "ok":
                return tools.ToolResult(
                    f"验收无法读取 {path}：{result.text}",
                    status="error",
                    error_code="verification_failed",
                    recovery=result.recovery,
                    evidence={"verifier": self.name, "source_error": result.error_code},
                )
            snapshots[path] = result.text
            versions[path] = result.evidence["version"]
        evidence = {"verifier": self.name, "versions": versions, "check": "acceptance"}
        try:
            failures = self.check(MappingProxyType(snapshots))
            if (
                type(failures) is not tuple
                or len(failures) > 20
                or any(
                    not isinstance(item, str) or not 1 <= len(item) <= 2000
                    for item in failures
                )
            ):
                raise ValueError(
                    "checker must return a bounded tuple of failure descriptions"
                )
        except Exception:
            return tools.ToolResult(
                "独立验收器异常，未确认通过；请检查宿主验收器。",
                status="error",
                error_code="verification_error",
                recovery="stop",
                evidence=evidence,
            )
        # Bind acceptance to exactly the snapshots checked. This detects ordinary
        # concurrent changes, not hostile races after this final observation.
        for path, version in versions.items():
            current = tools.execute_tool("read_file", {"path": path}, tool_context)
            if current.status != "ok" or current.evidence["version"] != version:
                return tools.ToolResult(
                    "验收期间文件已变化，结果失效；请重新观察并验收。",
                    status="error",
                    error_code="verification_stale",
                    recovery="replan",
                    evidence=evidence,
                )
        evidence["failures"] = list(failures)
        if failures:
            return tools.ToolResult(
                "独立验收未通过：\n" + "\n".join(failures),
                status="error",
                error_code="verification_failed",
                recovery="replan",
                evidence=evidence,
            )
        return tools.ToolResult("独立验收通过。", evidence=evidence)
