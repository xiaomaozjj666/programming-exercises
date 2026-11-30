#!/usr/bin/env python3
"""校验全部练习的题面、分层提示、stub、逐题测试及 stub 留白程度。"""

from __future__ import annotations

import ast
import json
import re
import sys
from pathlib import Path

from exercises.catalog import ROOT, configure_utf8_stdio

REQUIRED_README_SECTIONS = [
    "## 题目描述",
    "## 输入",
    "## 输出",
    "## 示例",
    "## 约束",
    "## 考察点",
]
REQUIRED_KEYS = {
    "id",
    "title",
    "language",
    "difficulty",
    "order",
    "reference",
    "stub",
    "test",
    "answer_markers",
}


def _read(path: Path, issues: list[str]) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        issues.append(f"{path}: 无法按 UTF-8 读取：{exc}")
        return ""


def _safe_path(
    root: Path, relative: object, exercise_id: str, issues: list[str]
) -> Path | None:
    if not isinstance(relative, str) or not relative.strip():
        issues.append(f"{exercise_id}: 路径必须是非空相对路径字符串：{relative!r}")
        return None
    path = Path(relative)
    if path.is_absolute() or ".." in path.parts:
        issues.append(f"{exercise_id}: 路径必须是仓库内的相对路径：{relative}")
        return None
    return root / path


def validate_exercises(root: Path = ROOT) -> list[str]:
    """返回全部问题；聚合错误便于维护者一次修复，而非遇错即停。"""
    issues: list[str] = []
    manifest_path = root / "exercises" / "manifest.json"
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        return [f"{manifest_path}: 无法读取有效 JSON：{exc}"]
    if (
        not isinstance(manifest, dict)
        or not isinstance(manifest.get("exercises"), list)
        or not manifest["exercises"]
    ):
        return [f"{manifest_path}: 必须包含非空 exercises 数组"]
    exercises = manifest["exercises"]
    seen_ids: set[str] = set()
    seen_orders: set[int] = set()
    referenced_sources: set[str] = set()
    declared_directories: set[str] = set()
    for index, exercise in enumerate(exercises):
        if not isinstance(exercise, dict):
            issues.append(f"exercises[{index}]: 必须是对象")
            continue
        exercise_id = (
            exercise.get("id")
            if isinstance(exercise.get("id"), str)
            else f"exercises[{index}]"
        )
        missing = REQUIRED_KEYS - exercise.keys()
        if missing:
            issues.append(f"{exercise_id}: 清单缺少字段 {sorted(missing)}")
            continue
        if exercise_id in seen_ids:
            issues.append(f"{exercise_id}: ID 重复")
        seen_ids.add(exercise_id)
        order = exercise["order"]
        if isinstance(order, bool) or not isinstance(order, int):
            issues.append(f"{exercise_id}: order 必须是整数")
        elif order in seen_orders:
            issues.append(f"{exercise_id}: order 重复：{order}")
        else:
            seen_orders.add(order)
        if not re.fullmatch(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*", exercise_id):
            issues.append(f"{exercise_id}: ID 必须使用小写 kebab-case")
        paths = {
            key: _safe_path(root, exercise[key], exercise_id, issues)
            for key in ("reference", "stub", "test")
        }
        if any(path is None for path in paths.values()):
            continue
        reference = paths["reference"]
        stub = paths["stub"]
        test = paths["test"]
        assert reference is not None and stub is not None and test is not None
        readme = stub.parent / "README.md"
        hints = stub.parent / "hints.md"
        declared_directories.add(stub.parent.relative_to(root).as_posix())
        referenced_sources.add(exercise["reference"])
        for label, path in (
            ("参考实现", reference),
            ("stub", stub),
            ("逐题测试", test),
            ("题面", readme),
            ("提示", hints),
        ):
            if not path.is_file():
                issues.append(
                    f"{exercise_id}: 缺少{label}文件 {path.relative_to(root)}"
                )
        if not all(path.is_file() for path in (reference, stub, test, readme, hints)):
            continue
        expected_test_name = "test_" + exercise_id.replace("-", "_") + ".py"
        if test.name != expected_test_name:
            issues.append(f"{exercise_id}: 测试文件应命名为 {expected_test_name}")
        if stub.parent != root / "exercises" / exercise_id:
            issues.append(f"{exercise_id}: stub 必须位于 exercises/{exercise_id}/")
        readme_text = _read(readme, issues)
        for section in REQUIRED_README_SECTIONS:
            if section not in readme_text:
                issues.append(f"{exercise_id}: 题面缺少章节 {section}")
        if len(readme_text.strip()) < 300:
            issues.append(f"{exercise_id}: 题面内容过短，不能提供完整输入输出合约")
        hints_text = _read(hints, issues)
        if hints_text.count("<details>") != 3 or hints_text.count("</details>") != 3:
            issues.append(f"{exercise_id}: hints.md 必须恰好包含三个独立折叠提示")
        for level in (1, 2, 3):
            if f"第 {level} 级" not in hints_text:
                issues.append(f"{exercise_id}: hints.md 缺少第 {level} 级提示")
        for path, text in ((readme, readme_text), (hints, hints_text)):
            if re.search(r"\b(?:TBD|FIXME)\b|待补充|占位题面", text, re.IGNORECASE):
                issues.append(f"{exercise_id}: {path.name} 含占位内容")
        stub_text = _read(stub, issues)
        reference_text = _read(reference, issues)
        if "TODO" not in stub_text:
            issues.append(f"{exercise_id}: stub 缺少 TODO 标记")
        if stub_text.strip() == reference_text.strip():
            issues.append(f"{exercise_id}: stub 与参考实现完全相同")
        markers = exercise["answer_markers"]
        if not isinstance(markers, list) or not all(
            isinstance(marker, str) for marker in markers
        ):
            issues.append(f"{exercise_id}: answer_markers 必须是正则字符串数组")
        else:
            for marker in markers:
                try:
                    if re.search(marker, reference_text) is None:
                        issues.append(
                            f"{exercise_id}: answer_marker 未匹配参考实现：{marker}"
                        )
                    if re.search(marker, stub_text) is not None:
                        issues.append(
                            f"{exercise_id}: stub 疑似包含答案实现片段：{marker}"
                        )
                except re.error as exc:
                    issues.append(
                        f"{exercise_id}: answer_marker 正则无效 {marker!r}：{exc}"
                    )
        if stub.suffix == ".py":
            try:
                tree = ast.parse(stub_text, filename=str(stub))
                functions = [
                    node
                    for node in ast.walk(tree)
                    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
                ]
                for function in functions:
                    if ast.get_docstring(function) is None:
                        issues.append(
                            f"{exercise_id}: Python stub 函数 {function.name} 缺少文档字符串"
                        )
            except SyntaxError as exc:
                issues.append(f"{exercise_id}: Python stub 语法错误：{exc}")
    expected_sources = {
        path.relative_to(root).as_posix()
        for directory, pattern in (
            ("c", "*.c"),
            ("cpp", "*.cpp"),
            ("js", "*.js"),
            ("python", "*.py"),
        )
        for path in (root / directory).glob(pattern)
        if path.is_file()
    }
    for source in sorted(expected_sources - referenced_sources):
        issues.append(f"未覆盖练习：{source} 没有 manifest 记录与四件套")
    for missing_source in sorted(referenced_sources - expected_sources):
        issues.append(f"manifest 引用了非练习源文件或不存在的文件：{missing_source}")
    actual_directories = {
        path.relative_to(root).as_posix()
        for path in (root / "exercises").iterdir()
        if path.is_dir() and path.name != "__pycache__"
    }
    for extra in sorted(actual_directories - declared_directories):
        issues.append(f"未登记的练习目录：{extra}")
    return issues


def main() -> int:
    configure_utf8_stdio()
    issues = validate_exercises()
    if issues:
        print("练习体系校验失败：", file=sys.stderr)
        for issue in issues:
            print(f"- {issue}", file=sys.stderr)
        return 1
    with (ROOT / "exercises" / "manifest.json").open(encoding="utf-8") as manifest_file:
        count = len(json.load(manifest_file)["exercises"])
    print(
        f"练习体系校验通过：{count}/{count} 题四件套完整，三级提示与 stub 启发式检查通过。"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
