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
            "hello.py": set(),
            "tools.py": {"config"},
            "agent_logging.py": {"config", "tools"},
            "context.py": {"agent_logging", "config", "tools"},
            "agent.py": {
                "agent_logging",
                "config",
                "context",
                "inference",
                "tools",
                "verification",
            },
            "memory.py": {"config", "tools"},
            "runtime.py": {"agent", "config", "inference", "memory", "tools"},
            "mcp.py": {"config", "tools"},
            "service.py": {"runtime"},
            "app.py": {"config", "mcp", "runtime", "service", "tools"},
            "inference.py": {"config"},
            "verification.py": {"tools"},
            "cli.py": {"agent", "agent_logging", "config", "tools"},
        }

        self.assertEqual(
            set(expected),
            {p.name for p in PROTOTYPE_ROOT.glob("*.py")} - {"main.py", "__init__.py"},
        )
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
            "VERSION",
            "SENSITIVE_FILE_NAMES",
            "UNSAFE_COMMAND_TOKENS",
            "SYSTEM_INSTRUCTIONS",
            "INFERENCE_PROFILES",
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

    def test_legacy_facade_functions_keep_unique_owners(self):
        module_names = ["config", "tools", "agent_logging", "context", "agent", "cli"]
        implementations = {}
        for module_name in module_names:
            tree = ast.parse(
                (PROTOTYPE_ROOT / f"{module_name}.py").read_text(encoding="utf-8")
            )
            module = getattr(main, module_name)
            for node in tree.body:
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    self.assertNotIn(node.name, implementations)
                    implementations[node.name] = getattr(module, node.name)

        # Freeze the legacy facade, not the number of internal helpers. New
        # implementation functions must not require changing a magic total.
        facade = {
            name: value
            for name, value in vars(main).items()
            if callable(value)
            and getattr(value, "__module__", "")
            in {f"prototype.{name}" for name in module_names}
        }
        self.assertEqual(len(facade), 55)
        for name, function in facade.items():
            self.assertIn(name, implementations)
            self.assertIs(function, implementations[name], name)


if __name__ == "__main__":
    unittest.main()
