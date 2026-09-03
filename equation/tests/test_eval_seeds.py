import json
import unittest
from pathlib import Path

from evals import runner
from prototype import tools


SEED_PATH = Path(__file__).resolve().parents[1] / "evals" / "seed_tasks.jsonl"


class EvalSeedTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.seeds = runner.load_seeds(SEED_PATH)

    def test_has_unique_tool_and_agent_seed_tasks(self):
        ids = [seed["id"] for seed in self.seeds]

        self.assertEqual(len(self.seeds), 14)
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(
            {
                kind: sum(seed["kind"] == kind for seed in self.seeds)
                for kind in {"tool", "agent"}
            },
            {"tool": 10, "agent": 4},
        )

    def test_seed_schema_separates_tool_actions_from_agent_tasks(self):
        for seed in self.seeds:
            with self.subTest(seed=seed["id"]):
                runner.validate_seed(seed)
                self.assertIsInstance(seed["workspace"]["files"], dict)
                self.assertIn(seed["expected"]["outcome"], runner.VALID_OUTCOMES)
                if seed["kind"] == "tool":
                    self.assertIn("action", seed)
                    self.assertEqual(
                        seed["expected"]["tools"], [seed["action"]["name"]]
                    )
                else:
                    self.assertNotIn("action", seed)

    def test_expected_tools_are_supported(self):
        supported = {schema["name"] for schema in tools.TOOL_SCHEMAS}

        for seed in self.seeds:
            self.assertTrue(
                set(seed["expected"]["tools"]).issubset(supported), seed["id"]
            )

    def test_seed_file_is_network_and_secret_free(self):
        serialized = SEED_PATH.read_text(encoding="utf-8").lower()
        self.assertNotIn("http://", serialized)
        self.assertNotIn("https://", serialized)
        self.assertNotIn("openai_api_key", serialized)


if __name__ == "__main__":
    unittest.main()
