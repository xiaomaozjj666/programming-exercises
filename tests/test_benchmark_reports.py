"""benchmark/check_reports.py 的结构化报告校验测试。"""

import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from benchmark import check_reports


class CheckReportsTest(unittest.TestCase):
    def setUp(self):
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary_directory.cleanup)
        self.dir = Path(self.temporary_directory.name)

    def _write(self, name: str, payload: object) -> Path:
        path = self.dir / name
        if isinstance(payload, str):
            path.write_text(payload, encoding="utf-8")
        else:
            path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
        return path

    def _ok_payload(self, lang: str) -> dict:
        return {
            "language": lang,
            "total": check_reports.EXPECTED_TOTAL,
            "passed": check_reports.EXPECTED_TOTAL,
            "failed": 0,
            "failures": [],
        }

    def test_valid_three_language_reports_pass(self):
        paths = [
            str(self._write(f"{lang}.json", self._ok_payload(lang)))
            for lang in ("cpp", "py", "js")
        ]
        out = io.StringIO()
        with redirect_stdout(out):
            code = check_reports.main(paths)
        self.assertEqual(code, 0)
        self.assertIn("校验通过", out.getvalue())

    def test_missing_and_duplicate_language_detected(self):
        p1 = str(self._write("cpp1.json", self._ok_payload("cpp")))
        p2 = str(self._write("cpp2.json", self._ok_payload("cpp")))
        err = io.StringIO()
        with redirect_stderr(err):
            code = check_reports.main([p1, p2])
        self.assertEqual(code, 1)
        text = err.getvalue()
        self.assertIn("重复的 language 报告", text)
        self.assertIn("缺少语言报告", text)

    def test_boolean_counts_and_wrong_total_rejected(self):
        bad_bool = self._write(
            "bool.json",
            {
                "language": "py",
                "total": True,
                "passed": 1,
                "failed": 0,
                "failures": [],
            },
        )
        _, issues = check_reports.check_report(bad_bool)
        self.assertTrue(any("total 必须是非负整数" in i for i in issues))

        wrong_total = self._write(
            "short.json",
            {"language": "py", "total": 5, "passed": 5, "failed": 0, "failures": []},
        )
        _, issues2 = check_reports.check_report(wrong_total)
        self.assertTrue(any("断言总数应为" in i for i in issues2))

    def test_nonzero_failures_and_inconsistent_failures_list_rejected(self):
        failed = self._write(
            "fail.json",
            {
                "language": "js",
                "total": check_reports.EXPECTED_TOTAL,
                "passed": check_reports.EXPECTED_TOTAL - 1,
                "failed": 1,
                "failures": ["BubbleSort"],
            },
        )
        _, issues = check_reports.check_report(failed)
        self.assertTrue(any("BubbleSort" in i for i in issues))

        inconsistent = self._write(
            "inconsistent.json",
            {
                "language": "js",
                "total": check_reports.EXPECTED_TOTAL,
                "passed": check_reports.EXPECTED_TOTAL,
                "failed": 0,
                "failures": ["stale"],
            },
        )
        _, issues2 = check_reports.check_report(inconsistent)
        self.assertTrue(any("failed 为 0 但 failures 非空" in i for i in issues2))

    def test_empty_argv_returns_two(self):
        err = io.StringIO()
        with redirect_stderr(err):
            code = check_reports.main([])
        self.assertEqual(code, 2)
        self.assertIn("用法", err.getvalue())

    def test_corrupt_json_and_non_object_rejected(self):
        corrupt = self._write("bad.json", "{not-json")
        lang, issues = check_reports.check_report(corrupt)
        self.assertIsNone(lang)
        self.assertTrue(any("无法读取有效 JSON" in i for i in issues))

        arr = self._write("arr.json", [1, 2, 3])
        lang2, issues2 = check_reports.check_report(arr)
        self.assertIsNone(lang2)
        self.assertTrue(any("必须是 JSON 对象" in i for i in issues2))


if __name__ == "__main__":
    unittest.main()
