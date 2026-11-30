"""练习清单读取层的边界测试。"""

import json
import tempfile
import unittest
from pathlib import Path

from exercises.catalog import ROOT, CatalogError, get_exercise, load_catalog


class CatalogTest(unittest.TestCase):
    def test_repository_catalog_contains_all_eight_sources_in_order(self):
        exercises = load_catalog()
        self.assertEqual(
            [exercise["id"] for exercise in exercises],
            [
                "c-hello",
                "c-char-counter",
                "cpp-hello",
                "cpp-base-converter",
                "js-hello",
                "js-base-converter",
                "python-hello",
                "python-base-converter",
            ],
        )
        for exercise in exercises:
            self.assertTrue((ROOT / exercise["reference"]).is_file())

    def test_unknown_id_lists_available_exercises(self):
        with self.assertRaisesRegex(CatalogError, "unknown.*c-hello"):
            get_exercise("unknown")

    def test_missing_manifest_has_actionable_error(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaisesRegex(CatalogError, "缺少练习清单"):
                load_catalog(Path(directory))

    def test_invalid_json_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "exercises").mkdir()
            (root / "exercises" / "manifest.json").write_text(
                "{broken", encoding="utf-8"
            )
            with self.assertRaisesRegex(CatalogError, "无法读取练习清单"):
                load_catalog(root)

    def test_malformed_exercise_entry_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "exercises").mkdir()
            (root / "exercises" / "manifest.json").write_text(
                json.dumps({"exercises": [{"id": "incomplete"}]}), encoding="utf-8"
            )
            with self.assertRaisesRegex(CatalogError, "缺少非空字符串字段"):
                load_catalog(root)

    def test_unknown_id_suggests_close_match(self):
        with self.assertRaisesRegex(CatalogError, "你是不是想找：c-hello"):
            get_exercise("c-helo")

    def test_configure_utf8_stdio_handles_reconfigurable_and_plain_streams(self):
        import io
        from unittest import mock

        from exercises.catalog import configure_utf8_stdio

        calls = []

        class FakeStream:
            def reconfigure(self, **kwargs):
                calls.append(kwargs)

        with (
            mock.patch("exercises.catalog.sys.stdout", FakeStream()),
            mock.patch("exercises.catalog.sys.stderr", io.StringIO()),
        ):
            configure_utf8_stdio()
        self.assertEqual(calls, [{"encoding": "utf-8", "errors": "replace"}])


if __name__ == "__main__":
    unittest.main()
