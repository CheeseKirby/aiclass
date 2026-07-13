import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from prototype import main


class ReplaceTextTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.base_dir = Path(self.temp_dir.name)
        self.project_root = self.base_dir / "project"
        self.project_root.mkdir()
        self.project_root_patch = patch.object(main, "PROJECT_ROOT", self.project_root)
        self.project_root_patch.start()

    def tearDown(self):
        self.project_root_patch.stop()
        self.temp_dir.cleanup()

    def write_project_file(self, path, content):
        file_path = self.project_root / path
        file_path.parent.mkdir(parents=True, exist_ok=True)
        file_path.write_text(content, encoding="utf-8")
        return file_path

    def test_replaces_one_exact_match_and_creates_backup(self):
        file_path = self.write_project_file("demo.txt", "第一行\n旧内容\n最后一行\n")

        result = main.replace_text("demo.txt", "旧内容", "新内容")

        self.assertIn("替换成功", result)
        self.assertIn("匹配次数：1", result)
        self.assertEqual(file_path.read_text(encoding="utf-8"), "第一行\n新内容\n最后一行\n")
        self.assertEqual(
            file_path.with_suffix(".txt.bak").read_text(encoding="utf-8"),
            "第一行\n旧内容\n最后一行\n",
        )

    def test_rejects_when_old_text_is_not_found_without_changing_file(self):
        file_path = self.write_project_file("demo.txt", "原始内容\n")

        result = main.replace_text("demo.txt", "不存在", "新内容")

        self.assertIn("没有找到 old_text", result)
        self.assertEqual(file_path.read_text(encoding="utf-8"), "原始内容\n")
        self.assertFalse(file_path.with_suffix(".txt.bak").exists())

    def test_rejects_when_old_text_matches_more_than_once(self):
        file_path = self.write_project_file("demo.txt", "重复\n中间\n重复\n")

        result = main.replace_text("demo.txt", "重复", "新内容")

        self.assertIn("找到 2 次", result)
        self.assertEqual(file_path.read_text(encoding="utf-8"), "重复\n中间\n重复\n")
        self.assertFalse(file_path.with_suffix(".txt.bak").exists())

    def test_rejects_empty_old_text(self):
        file_path = self.write_project_file("demo.txt", "原始内容\n")

        result = main.replace_text("demo.txt", "", "新内容")

        self.assertIn("old_text 不能为空", result)
        self.assertEqual(file_path.read_text(encoding="utf-8"), "原始内容\n")

    def test_rejects_sensitive_file(self):
        file_path = self.write_project_file(".env", "SECRET=old\n")

        result = main.replace_text(".env", "old", "new")

        self.assertIn("不允许修改", result)
        self.assertEqual(file_path.read_text(encoding="utf-8"), "SECRET=old\n")

    def test_rejects_path_outside_project(self):
        outside_file = self.base_dir / "outside.txt"
        outside_file.write_text("old", encoding="utf-8")

        result = main.replace_text(str(outside_file), "old", "new")

        self.assertIn("只能修改当前项目目录", result)
        self.assertEqual(outside_file.read_text(encoding="utf-8"), "old")

    def test_tool_schema_and_dispatcher_expose_replace_text(self):
        self.write_project_file("demo.txt", "old")

        tool_names = [schema["name"] for schema in main.TOOL_SCHEMAS]
        result = main.dispatch_tool(
            "replace_text",
            {"path": "demo.txt", "old_text": "old", "new_text": "new"},
        )

        self.assertIn("replace_text", tool_names)
        self.assertIn("替换成功", result)


if __name__ == "__main__":
    unittest.main()
