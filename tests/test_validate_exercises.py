"""四件套校验器的正向与变异测试，避免校验规则形同虚设。"""

import json
import shutil
import tempfile
import unittest
from pathlib import Path

from exercises.catalog import ROOT
from validate_exercises import validate_exercises


class ValidateExercisesTest(unittest.TestCase):
    def setUp(self):
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary_directory.cleanup)
        self.root = Path(self.temporary_directory.name) / "repo"
        self.root.mkdir()
        shutil.copytree(
            ROOT / "exercises",
            self.root / "exercises",
            ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
        )
        manifest = json.loads(
            (self.root / "exercises" / "manifest.json").read_text(encoding="utf-8")
        )
        for exercise in manifest["exercises"]:
            source = ROOT / exercise["reference"]
            destination = self.root / exercise["reference"]
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, destination)

    def issues_for(self, relative_path, new_text=None, delete=False):
        path = self.root / relative_path
        if delete:
            path.unlink()
        else:
            path.write_text(new_text, encoding="utf-8")
        return validate_exercises(self.root)

    def test_complete_repository_passes(self):
        self.assertEqual(validate_exercises(self.root), [])

    def test_missing_readme_is_detected(self):
        issues = self.issues_for("exercises/c-hello/README.md", delete=True)
        self.assertTrue(any("缺少题面文件" in issue for issue in issues))

    def test_missing_hint_level_is_detected(self):
        path = self.root / "exercises/c-hello/hints.md"
        issues = self.issues_for(
            "exercises/c-hello/hints.md",
            path.read_text(encoding="utf-8").replace("第 2 级", "进阶"),
        )
        self.assertTrue(any("缺少第 2 级提示" in issue for issue in issues))

    def test_missing_stub_is_detected(self):
        issues = self.issues_for("exercises/c-hello/stub.c", delete=True)
        self.assertTrue(any("缺少stub文件" in issue for issue in issues))

    def test_missing_individual_test_is_detected(self):
        issues = self.issues_for("exercises/test_c_hello.py", delete=True)
        self.assertTrue(any("缺少逐题测试文件" in issue for issue in issues))

    def test_answer_fragment_in_stub_is_detected(self):
        issues = self.issues_for(
            "exercises/c-hello/stub.c",
            '#include <stdio.h>\nint main(void) { printf("Hello, C!\\n"); /* TODO */ return 0; }\n',
        )
        self.assertTrue(any("疑似包含答案实现片段" in issue for issue in issues))

    def test_stub_identical_to_reference_is_detected(self):
        reference = (self.root / "c/hello.c").read_text(encoding="utf-8")
        issues = self.issues_for("exercises/c-hello/stub.c", reference)
        self.assertTrue(any("stub 与参考实现完全相同" in issue for issue in issues))

    def test_placeholder_readme_is_detected(self):
        path = self.root / "exercises/c-hello/README.md"
        issues = self.issues_for(
            "exercises/c-hello/README.md",
            path.read_text(encoding="utf-8") + "\n待补充\n",
        )
        self.assertTrue(any("含占位内容" in issue for issue in issues))

    def test_uncovered_source_file_is_detected(self):
        (self.root / "c" / "new_exercise.c").write_text(
            "int main(void) { return 0; }\n", encoding="utf-8"
        )
        issues = validate_exercises(self.root)
        self.assertTrue(
            any("未覆盖练习：c/new_exercise.c" in issue for issue in issues)
        )

    def test_unregistered_exercise_directory_is_detected(self):
        (self.root / "exercises" / "orphan").mkdir()
        issues = validate_exercises(self.root)
        self.assertTrue(any("未登记的练习目录" in issue for issue in issues))

    def test_python_function_docstring_is_required(self):
        path = self.root / "exercises/python-hello/stub.py"
        text = (
            "\n".join(
                "    pass" if "打印题面规定的问候语" in line else line
                for line in path.read_text(encoding="utf-8").splitlines()
            )
            + "\n"
        )
        issues = self.issues_for("exercises/python-hello/stub.py", text)
        self.assertTrue(any("缺少文档字符串" in issue for issue in issues), issues)

    def test_non_string_path_field_is_reported_without_crashing(self):
        manifest_path = self.root / "exercises" / "manifest.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        manifest["exercises"][0]["stub"] = None
        issues = self.issues_for(
            "exercises/manifest.json", json.dumps(manifest, ensure_ascii=False)
        )
        self.assertTrue(any("非空相对路径字符串" in issue for issue in issues), issues)

    def test_boolean_or_duplicate_order_is_detected(self):
        manifest_path = self.root / "exercises" / "manifest.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        manifest["exercises"][0]["order"] = True
        manifest["exercises"][2]["order"] = manifest["exercises"][1]["order"]
        issues = self.issues_for(
            "exercises/manifest.json", json.dumps(manifest, ensure_ascii=False)
        )
        self.assertTrue(any("order 必须是整数" in issue for issue in issues), issues)
        self.assertTrue(any("order 重复" in issue for issue in issues), issues)


if __name__ == "__main__":
    unittest.main()
