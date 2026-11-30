#!/usr/bin/env python3
"""校验三语基准测试写出的 JSON 报告。

CI 只依赖测试运行器的退出码与这里校验的结构化结果，不再统计输出文本中的
PASS/FAIL 字样，因此调整提示措辞不会让判定结论翻转。
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

# 每个语言的断言数；增删 benchmark 断言时同步更新这里
EXPECTED_TOTAL = 23
EXPECTED_LANGUAGES = {"cpp", "js", "py"}


def check_report(path: Path) -> tuple[str | None, list[str]]:
    """返回 (language, 问题列表)；报告不可读时 language 为 None。"""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        return None, [f"{path}: 无法读取有效 JSON 报告：{exc}"]
    if not isinstance(data, dict):
        return None, [f"{path}: 报告必须是 JSON 对象"]

    issues: list[str] = []
    language = data.get("language")
    if not isinstance(language, str) or not language:
        issues.append(f"{path}: 缺少非空 language 字段")
        language = None
    numbers = {}
    for key in ("total", "passed", "failed"):
        value = data.get(key)
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            issues.append(f"{path}: {key} 必须是非负整数")
        else:
            numbers[key] = value
    failures = data.get("failures")
    if not isinstance(failures, list) or not all(
        isinstance(item, str) for item in failures
    ):
        issues.append(f"{path}: failures 必须是字符串数组")
        failures = []
    if issues:
        return language, issues

    total, passed, failed = numbers["total"], numbers["passed"], numbers["failed"]
    if failed != 0:
        issues.append(f"{path}: {failed} 项断言失败：{', '.join(failures)}")
    if passed + failed != total:
        issues.append(
            f"{path}: passed + failed 必须等于 total（{passed} + {failed} != {total}）"
        )
    if total != EXPECTED_TOTAL:
        issues.append(
            f"{path}: 断言总数应为 {EXPECTED_TOTAL}，实际 {total}"
            "（增删断言时同步更新 benchmark/check_reports.py）"
        )
    if failed == 0 and failures:
        issues.append(f"{path}: failed 为 0 但 failures 非空")
    return language, issues


def _configure_utf8_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if callable(reconfigure):
            try:
                reconfigure(encoding="utf-8", errors="replace")
            except (OSError, ValueError):
                pass


def main(argv: list[str]) -> int:
    _configure_utf8_stdio()
    if not argv:
        print(
            "用法: python benchmark/check_reports.py <cpp.json> <py.json> <js.json>",
            file=sys.stderr,
        )
        return 2
    issues: list[str] = []
    seen: set[str] = set()
    for raw in argv:
        language, report_issues = check_report(Path(raw))
        issues.extend(report_issues)
        if language is not None:
            if language in seen:
                issues.append(f"重复的 language 报告：{language}")
            seen.add(language)
    missing = EXPECTED_LANGUAGES - seen
    if missing:
        issues.append(f"缺少语言报告：{', '.join(sorted(missing))}")
    unexpected = seen - EXPECTED_LANGUAGES
    if unexpected:
        issues.append(f"未知语言报告：{', '.join(sorted(unexpected))}")
    if issues:
        print("基准结构化结果校验失败：", file=sys.stderr)
        for issue in issues:
            print(f"- {issue}", file=sys.stderr)
        return 1
    print(
        "基准结构化结果校验通过："
        f"{'/'.join(sorted(seen))} 各 {EXPECTED_TOTAL}/{EXPECTED_TOTAL} 项断言通过。"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
