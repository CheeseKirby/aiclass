import ast
import unittest
from pathlib import Path

from prototype import cli, config, main


PROJECT_ROOT = Path(__file__).resolve().parents[1]
PROTOTYPE_ROOT = PROJECT_ROOT / "prototype"


class ModuleBoundaryTests(unittest.TestCase):
    def test_main_is_a_function_free_compatibility_facade(self):
        tree = ast.parse((PROTOTYPE_ROOT / "main.py").read_text(encoding="utf-8"))

        self.assertFalse(
            any(
                isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
                for node in tree.body
            )
        )
        self.assertIs(main.main, cli.main)
        self.assertEqual(main.AGENT_NAME, config.AGENT_NAME)

    def test_internal_dependencies_match_the_documented_dag(self):
        expected = {
            "config.py": set(),
            "tools.py": {"config"},
            "agent_logging.py": {"config", "tools"},
            "context.py": {"agent_logging", "config", "tools"},
            "agent.py": {"agent_logging", "config", "context", "tools"},
            "cli.py": {"agent", "agent_logging", "config", "tools"},
        }

        for filename, expected_imports in expected.items():
            with self.subTest(module=filename):
                tree = ast.parse(
                    (PROTOTYPE_ROOT / filename).read_text(encoding="utf-8")
                )
                actual_imports = {
                    alias.name
                    for node in tree.body
                    if isinstance(node, ast.ImportFrom)
                    and node.level == 1
                    and node.module is None
                    for alias in node.names
                }
                self.assertEqual(actual_imports, expected_imports)

    def test_configuration_constants_have_one_internal_owner(self):
        constant_names = {
            "PROJECT_ROOT",
            "ENV_FILE",
            "MAX_FILE_BYTES",
            "MAX_SEARCH_RESULTS",
            "COMMAND_TIMEOUT_SECONDS",
            "LLM_MAX_ATTEMPTS",
            "LLM_RETRY_BASE_DELAY_SECONDS",
            "CONTEXT_MAX_CHARS",
            "CONTEXT_SUMMARY_MAX_CHARS",
            "CONTEXT_RESULT_PREVIEW_CHARS",
            "IGNORED_DIRS",
            "CONFIG_KEYS",
            "AGENT_NAME",
            "SENSITIVE_FILE_NAMES",
            "UNSAFE_COMMAND_TOKENS",
            "SYSTEM_INSTRUCTIONS",
        }

        for path in PROTOTYPE_ROOT.glob("*.py"):
            if path.name in {"config.py", "main.py"}:
                continue
            tree = ast.parse(path.read_text(encoding="utf-8"))
            assigned = {
                target.id
                for node in tree.body
                if isinstance(node, ast.Assign)
                for target in node.targets
                if isinstance(target, ast.Name)
            }
            self.assertFalse(constant_names & assigned, path.name)

    def test_all_55_implementation_functions_live_outside_main(self):
        module_names = ["config", "tools", "agent_logging", "context", "agent", "cli"]
        function_count = 0
        for module_name in module_names:
            tree = ast.parse(
                (PROTOTYPE_ROOT / f"{module_name}.py").read_text(encoding="utf-8")
            )
            function_count += sum(
                isinstance(node, ast.FunctionDef) for node in tree.body
            )

        self.assertEqual(function_count, 55)


if __name__ == "__main__":
    unittest.main()
