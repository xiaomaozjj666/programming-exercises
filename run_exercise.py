#!/usr/bin/env python3
"""统一的逐题测试入口：默认测试 learner stub，也可校验参考实现。"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

from exercises.catalog import (
    ROOT,
    CatalogError,
    configure_utf8_stdio,
    get_exercise,
    load_catalog,
)


def run_exercises(exercise_ids: list[str], reference: bool = False) -> list[str]:
    """依次运行指定练习，返回失败 ID；每个测试进程仍输出完整断言详情。"""
    environment = os.environ.copy()
    environment["EXERCISE_MODE"] = "reference" if reference else "learner"
    environment["PYTHONUTF8"] = "1"
    environment["PYTHONIOENCODING"] = "utf-8"
    failures: list[str] = []
    for exercise_id in exercise_ids:
        exercise = get_exercise(exercise_id)
        module = Path(exercise["test"]).with_suffix("").as_posix().replace("/", ".")
        mode_label = "参考实现" if reference else "学习者 stub"
        print(
            f"\n===== {exercise_id} · {exercise['title']} · {mode_label} =====",
            flush=True,
        )
        completed = subprocess.run(
            [sys.executable, "-m", "unittest", module, "-v"],
            cwd=ROOT,
            env=environment,
            check=False,
        )
        if completed.returncode != 0:
            failures.append(exercise_id)
    total = len(exercise_ids)
    print(f"\n逐题测试汇总：通过 {total - len(failures)}/{total} 题")
    if failures:
        print("未通过：" + ", ".join(failures))
        if not reference:
            print(
                f"提示：可查看 exercises/{failures[0]}/hints.md 逐级展开思路提示。"
            )
    return failures


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "ids", nargs="*", metavar="EXERCISE_ID", help="要运行的一到多个练习 ID"
    )
    parser.add_argument("--all", action="store_true", help="按清单顺序运行全部练习")
    parser.add_argument(
        "--list", action="store_true", help="只列出练习、语言与难度，不运行测试"
    )
    parser.add_argument(
        "--reference",
        action="store_true",
        help="维护者模式：测试 reference 参考实现，而非学习者 stub",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    configure_utf8_stdio()
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        exercises = load_catalog()
        if args.list:
            if args.ids or args.all:
                parser.error("--list 不能与 ID 或 --all 同时使用")
            print(f"{'练习 ID':<22} {'语言':<10} {'难度':<4} 标题")
            print("-" * 64)
            for exercise in exercises:
                print(
                    f"{exercise['id']:<24} "
                    f"{exercise.get('language', '-'):<12} "
                    f"{exercise.get('difficulty', '未标注'):<4} "
                    f"{exercise['title']}"
                )
            print(f"共 {len(exercises)} 题")
            return 0
        if args.all and args.ids:
            parser.error("--all 不能与练习 ID 同时使用")
        if not args.all and not args.ids:
            parser.error("请提供练习 ID，或使用 --all；--list 可查看全部题目")
        exercise_ids = (
            [exercise["id"] for exercise in exercises]
            if args.all
            else list(dict.fromkeys(args.ids))
        )
        for exercise_id in exercise_ids:
            get_exercise(exercise_id)
        return 1 if run_exercises(exercise_ids, reference=args.reference) else 0
    except KeyboardInterrupt:
        print("\n已中断。", file=sys.stderr)
        return 130
    except CatalogError as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
