"""本地进度记录、时间语义与 CLI 门控测试。"""

import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

import progress
from exercises.catalog import CatalogError


class ProgressTest(unittest.TestCase):
    def setUp(self):
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary_directory.cleanup)
        self.path = Path(self.temporary_directory.name) / "progress.json"

    def test_missing_file_is_empty_progress(self):
        self.assertEqual(
            progress.load_progress(self.path), {"version": 1, "exercises": {}}
        )

    def test_mark_completed_persists_timestamp(self):
        record = progress.mark_completed("c-hello", self.path, "2026-11-05T08:00:00Z")
        self.assertEqual(record["first_passed_at"], "2026-11-05T08:00:00Z")
        stored = json.loads(self.path.read_text(encoding="utf-8"))
        self.assertEqual(stored["exercises"]["c-hello"], record)
        self.assertEqual(list(self.path.parent.glob("*.tmp")), [])

    def test_repeated_mark_preserves_first_and_updates_last(self):
        progress.mark_completed("c-hello", self.path, "2026-11-05T08:00:00Z")
        record = progress.mark_completed("c-hello", self.path, "2026-11-05T09:00:00Z")
        self.assertEqual(record["first_passed_at"], "2026-11-05T08:00:00Z")
        self.assertEqual(record["last_passed_at"], "2026-11-05T09:00:00Z")

    def test_generated_timestamp_is_utc(self):
        record = progress.mark_completed("c-hello", self.path)
        self.assertRegex(
            record["last_passed_at"], r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$"
        )

    def test_unmark_removes_record_and_is_idempotent(self):
        progress.mark_completed("c-hello", self.path, "2026-11-05T08:00:00Z")
        self.assertTrue(progress.unmark_completed("c-hello", self.path))
        self.assertFalse(progress.unmark_completed("c-hello", self.path))
        self.assertEqual(progress.load_progress(self.path)["exercises"], {})

    def test_unknown_id_does_not_create_progress_file(self):
        with self.assertRaises(CatalogError):
            progress.mark_completed("unknown", self.path)
        self.assertFalse(self.path.exists())

    def test_corrupt_json_is_not_silently_overwritten(self):
        self.path.write_text("not json", encoding="utf-8")
        with self.assertRaisesRegex(progress.ProgressError, "无法读取进度文件"):
            progress.load_progress(self.path)
        self.assertEqual(self.path.read_text(encoding="utf-8"), "not json")

    def test_invalid_record_shape_is_rejected(self):
        self.path.write_text(
            json.dumps({"version": 1, "exercises": {"c-hello": {}}}), encoding="utf-8"
        )
        with self.assertRaisesRegex(progress.ProgressError, "缺少通过时间"):
            progress.load_progress(self.path)

    def test_status_reports_completion_count_and_time(self):
        progress.mark_completed("c-hello", self.path, "2026-11-05T08:00:00Z")
        output = io.StringIO()
        with redirect_stdout(output):
            progress.print_status(self.path)
        self.assertIn("[x] c-hello", output.getvalue())
        self.assertIn("完成 1/8 题", output.getvalue())
        self.assertIn("2026-11-05T08:00:00Z", output.getvalue())

    def test_cli_marks_only_after_tests_pass(self):
        with mock.patch("progress.run_exercises", return_value=[]):
            result = progress.main(["--mark", "c-hello", "--file", str(self.path)])
        self.assertEqual(result, 0)
        self.assertIn("c-hello", progress.load_progress(self.path)["exercises"])

    def test_cli_failed_tests_leave_no_completion_record(self):
        output = io.StringIO()
        with (
            mock.patch("progress.run_exercises", return_value=["c-hello"]),
            redirect_stdout(output),
        ):
            result = progress.main(["--mark", "c-hello", "--file", str(self.path)])
        self.assertEqual(result, 1)
        self.assertFalse(self.path.exists())
        self.assertIn("尚未记录", output.getvalue())

    def test_cli_corrupt_progress_returns_two(self):
        self.path.write_text("broken", encoding="utf-8")
        errors = io.StringIO()
        with redirect_stderr(errors):
            result = progress.main(["--status", "--file", str(self.path)])
        self.assertEqual(result, 2)
        self.assertIn("错误", errors.getvalue())


if __name__ == "__main__":
    unittest.main()
