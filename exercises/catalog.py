"""练习清单的最小读取层，供 runner、进度工具与校验器复用。"""

from __future__ import annotations

import difflib
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]


def configure_utf8_stdio() -> None:
    """尽量将标准输出/错误设为 UTF-8，避免 Windows 默认代码页输出中文乱码或抛错。"""
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if callable(reconfigure):
            try:
                reconfigure(encoding="utf-8", errors="replace")
            except (OSError, ValueError):
                pass


class CatalogError(ValueError):
    """练习清单不存在、格式错误或题目 ID 未知。"""


def load_catalog(root: Path = ROOT) -> list[dict[str, Any]]:
    """读取并按 order、id 排序返回练习；此处只做运行所需的基本校验。"""
    manifest = root / "exercises" / "manifest.json"
    try:
        data = json.loads(manifest.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise CatalogError(f"缺少练习清单：{manifest}") from exc
    except (OSError, json.JSONDecodeError) as exc:
        raise CatalogError(f"无法读取练习清单 {manifest}：{exc}") from exc
    if not isinstance(data, dict) or not isinstance(data.get("exercises"), list):
        raise CatalogError("练习清单必须是包含 exercises 数组的 JSON 对象")
    exercises = data["exercises"]
    for index, exercise in enumerate(exercises):
        if not isinstance(exercise, dict):
            raise CatalogError(f"exercises[{index}] 必须是对象")
        for key in ("id", "title", "reference", "stub", "test"):
            if not isinstance(exercise.get(key), str) or not exercise[key]:
                raise CatalogError(f"exercises[{index}] 缺少非空字符串字段 {key}")
    try:
        return sorted(exercises, key=lambda item: (item.get("order", 0), item["id"]))
    except TypeError as exc:
        raise CatalogError("练习 order 必须为可比较的整数") from exc


def get_exercise(exercise_id: str, root: Path = ROOT) -> dict[str, Any]:
    """按 ID 获取练习，错误消息中附带拼写相近建议与全部可用 ID。"""
    exercises = load_catalog(root)
    for exercise in exercises:
        if exercise["id"] == exercise_id:
            return exercise
    ids = [item["id"] for item in exercises]
    matches = difflib.get_close_matches(exercise_id, ids, n=1, cutoff=0.6)
    hint = f"（你是不是想找：{matches[0]}？）" if matches else ""
    available = ", ".join(ids)
    raise CatalogError(f"未知练习 ID：{exercise_id}{hint}；可用：{available}")
