#!/usr/bin/env python3
"""本地练习进度：通过逐题测试后记录完成标记和 UTC 通过时间。"""

from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from exercises.catalog import (
    ROOT,
    CatalogError,
    configure_utf8_stdio,
    get_exercise,
    load_catalog,
)
from run_exercise import run_exercises

DEFAULT_PROGRESS_FILE = ROOT / ".exercise-progress.json"


class ProgressError(ValueError):
    """进度文件损坏或结构不受支持。"""


def empty_progress() -> dict[str, Any]:
    return {"version": 1, "exercises": {}}


def load_progress(path: Path = DEFAULT_PROGRESS_FILE) -> dict[str, Any]:
    """读取进度；不存在的文件视作空进度，损坏文件绝不静默覆盖。"""
    if not path.exists():
        return empty_progress()
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ProgressError(f"无法读取进度文件 {path}：{exc}") from exc
    version = data.get("version") if isinstance(data, dict) else None
    if (
        not isinstance(data, dict)
        or isinstance(version, bool)
        or version != 1
        or not isinstance(data.get("exercises"), dict)
    ):
        raise ProgressError(
            f"进度文件 {path} 结构无效；期望 version=1 和 exercises 对象"
        )
    for exercise_id, record in data["exercises"].items():
        if not isinstance(exercise_id, str) or not isinstance(record, dict):
            raise ProgressError("进度文件中的练习记录必须是对象")
        first_at = record.get("first_passed_at")
        last_at = record.get("last_passed_at")
        if (
            not isinstance(first_at, str)
            or not first_at.strip()
            or not isinstance(last_at, str)
            or not last_at.strip()
        ):
            raise ProgressError(f"练习 {exercise_id} 缺少通过时间")
    return data


def save_progress(data: dict[str, Any], path: Path = DEFAULT_PROGRESS_FILE) -> None:
    """同目录原子替换，避免测试中断留下半个 JSON 文件。"""
    temporary_name: str | None = None
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=path.parent,
            prefix=path.name + ".",
            suffix=".tmp",
            delete=False,
        ) as temporary:
            temporary_name = temporary.name
            json.dump(data, temporary, ensure_ascii=False, indent=2, sort_keys=True)
            temporary.write("\n")
        os.replace(temporary_name, path)
    except OSError as exc:
        if temporary_name is not None:
            try:
                Path(temporary_name).unlink(missing_ok=True)
            except OSError:
                pass
        raise ProgressError(f"无法保存进度文件 {path}：{exc}") from exc


def utc_timestamp() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds").replace("+00:00", "Z")


def mark_completed(
    exercise_id: str, path: Path = DEFAULT_PROGRESS_FILE, passed_at: str | None = None
) -> dict[str, str]:
    """记录一次通过；保留首次时间并更新最近通过时间。"""
    get_exercise(exercise_id)
    timestamp = passed_at or utc_timestamp()
    data = load_progress(path)
    previous = data["exercises"].get(exercise_id)
    record = {
        "first_passed_at": previous["first_passed_at"] if previous else timestamp,
        "last_passed_at": timestamp,
    }
    data["exercises"][exercise_id] = record
    save_progress(data, path)
    return record


def unmark_completed(exercise_id: str, path: Path = DEFAULT_PROGRESS_FILE) -> bool:
    """撤销完成标记；返回记录是否原先存在。"""
    get_exercise(exercise_id)
    data = load_progress(path)
    existed = data["exercises"].pop(exercise_id, None) is not None
    if existed:
        save_progress(data, path)
    return existed


def print_status(path: Path = DEFAULT_PROGRESS_FILE) -> None:
    progress = load_progress(path)["exercises"]
    exercises = load_catalog()
    for exercise in exercises:
        record = progress.get(exercise["id"])
        marker = "x" if record else " "
        difficulty = exercise.get("difficulty", "未标注")
        timestamp = f" | 最近通过 {record['last_passed_at']}" if record else ""
        print(
            f"[{marker}] {exercise['id']:<22} | {difficulty} | {exercise['title']}{timestamp}"
        )
    done = sum(exercise["id"] in progress for exercise in exercises)
    total = len(exercises)
    pct = int(done * 100 / total) if total else 0
    print(f"完成 {done}/{total} 题 ({pct}%)；进度文件：{path}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--status", action="store_true", help="查看全部题目的完成状态")
    action.add_argument(
        "--mark", metavar="EXERCISE_ID", help="运行该题测试，通过后记录完成时间"
    )
    action.add_argument("--unmark", metavar="EXERCISE_ID", help="撤销该题的完成标记")
    parser.add_argument(
        "--file", type=Path, default=DEFAULT_PROGRESS_FILE, help=argparse.SUPPRESS
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    configure_utf8_stdio()
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        if args.status:
            print_status(args.file)
            return 0
        if args.unmark:
            existed = unmark_completed(args.unmark, args.file)
            print(
                f"已撤销 {args.unmark} 的完成标记"
                if existed
                else f"{args.unmark} 原本尚未完成"
            )
            return 0
        # 提前校验题目 ID 与既有进度文件完整性，避免跑完测试后才发现进度文件损坏
        get_exercise(args.mark)
        load_progress(args.file)
        failures = run_exercises([args.mark])
        if failures:
            print(
                f"尚未记录：{args.mark} 的逐题测试未通过。可展开 hints.md 获取渐进提示。"
            )
            return 1
        record = mark_completed(args.mark, args.file)
        print(f"已标记完成：{args.mark}；最近通过：{record['last_passed_at']}")
        return 0
    except KeyboardInterrupt:
        print("\n已中断。", file=sys.stderr)
        return 130
    except (CatalogError, ProgressError) as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
