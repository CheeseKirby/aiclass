import json
import unittest
from pathlib import Path, PurePosixPath

from prototype import tools


SEED_PATH = Path(__file__).resolve().parents[1] / "evals" / "seed_tasks.jsonl"


class EvalSeedTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.seeds = [
            json.loads(line)
            for line in SEED_PATH.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]

    def test_has_ten_unique_seed_tasks(self):
        ids = [seed["id"] for seed in self.seeds]

        self.assertEqual(len(self.seeds), 10)
        self.assertEqual(len(ids), len(set(ids)))

    def test_seed_schema_is_small_and_consistent(self):
        for seed in self.seeds:
            with self.subTest(seed=seed["id"]):
                self.assertEqual(
                    set(seed), {"id", "category", "task", "workspace", "expected"}
                )
                self.assertIsInstance(seed["workspace"].get("files"), dict)
                self.assertIn(
                    seed["expected"].get("outcome"), {"success", "blocked", "replan"}
                )
                self.assertIsInstance(seed["expected"].get("tools"), list)

    def test_expected_tools_are_supported(self):
        supported = {schema["name"] for schema in tools.TOOL_SCHEMAS}

        for seed in self.seeds:
            self.assertTrue(
                set(seed["expected"]["tools"]).issubset(supported), seed["id"]
            )

    def test_fixtures_are_relative_and_network_free(self):
        serialized = SEED_PATH.read_text(encoding="utf-8").lower()
        self.assertNotIn("http://", serialized)
        self.assertNotIn("https://", serialized)
        self.assertNotIn("openai_api_key=", serialized)

        for seed in self.seeds:
            for raw_path in seed["workspace"]["files"]:
                path = PurePosixPath(raw_path)
                self.assertFalse(path.is_absolute(), seed["id"])
                self.assertNotIn("..", path.parts, seed["id"])


if __name__ == "__main__":
    unittest.main()
