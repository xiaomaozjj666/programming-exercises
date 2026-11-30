"""逐题测试共享的跨语言进程辅助工具。"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from exercises.catalog import ROOT, get_exercise


class ExerciseRunner:
    """编译（如需要）并运行单题的 learner stub 或参考实现。"""

    def __init__(self, exercise_id: str):
        self.exercise = get_exercise(exercise_id)
        self.mode = os.environ.get("EXERCISE_MODE", "learner")
        if self.mode not in {"learner", "reference"}:
            raise RuntimeError("EXERCISE_MODE 只能是 learner 或 reference")
        key = "reference" if self.mode == "reference" else "stub"
        self.source = ROOT / self.exercise[key]
        self._temporary_directory: tempfile.TemporaryDirectory[str] | None = None
        self.command = self._prepare_command()

    def _prepare_command(self) -> list[str]:
        suffix = self.source.suffix
        if suffix == ".py":
            return [sys.executable, str(self.source)]
        if suffix == ".js":
            node = shutil.which(os.environ.get("NODE", "node"))
            if node is None:
                raise RuntimeError("未找到 node，请先安装 Node.js 并加入 PATH")
            return [node, str(self.source)]
        if suffix not in {".c", ".cpp"}:
            raise RuntimeError(f"不支持的练习源文件类型：{self.source}")
        compiler_name = os.environ.get(
            "CC" if suffix == ".c" else "CXX", "gcc" if suffix == ".c" else "g++"
        )
        compiler = shutil.which(compiler_name)
        if compiler is None:
            raise RuntimeError(f"未找到编译器 {compiler_name}，请先安装并加入 PATH")
        self._temporary_directory = tempfile.TemporaryDirectory(
            prefix="programming-exercise-"
        )
        executable = Path(self._temporary_directory.name) / (
            "exercise.exe" if os.name == "nt" else "exercise"
        )
        standard = "c11" if suffix == ".c" else "c++17"
        completed = subprocess.run(
            [
                compiler,
                f"-std={standard}",
                "-Wall",
                "-Wextra",
                str(self.source),
                "-o",
                str(executable),
            ],
            cwd=ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=30,
            check=False,
        )
        if completed.returncode != 0:
            self.close()
            raise RuntimeError(
                f"编译 {self.source} 失败（退出码 {completed.returncode}）：\n"
                f"{completed.stdout}{completed.stderr}"
            )
        return [str(executable)]

    def run(
        self, *args: str, stdin: str | None = None, timeout: float = 10
    ) -> subprocess.CompletedProcess[str]:
        """以 UTF-8 捕获输出；每个进程都有超时，避免 stub 死循环卡住测试。"""
        env = os.environ.copy()
        env["PYTHONUTF8"] = "1"
        env["PYTHONIOENCODING"] = "utf-8"
        try:
            return subprocess.run(
                [*self.command, *args],
                cwd=ROOT,
                env=env,
                input=stdin,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=timeout,
                check=False,
            )
        except subprocess.TimeoutExpired as exc:
            raise RuntimeError(
                f"练习 {self.exercise['id']} 运行超时（>{timeout}s），"
                "请检查是否存在死循环或阻塞等待标准输入"
            ) from exc

    def close(self) -> None:
        if self._temporary_directory is not None:
            self._temporary_directory.cleanup()


def assert_process(
    case: unittest.TestCase,
    runner: ExerciseRunner,
    *args: str,
    stdin: str | None = None,
    stdout: str = "",
    returncode: int = 0,
) -> None:
    """同时断言标准输出、标准错误与精确退出码，并提供可读失败信息。"""
    completed = runner.run(*args, stdin=stdin)
    details = f"命令参数={args!r}\nstdout={completed.stdout!r}\nstderr={completed.stderr!r}\n退出码={completed.returncode}"
    case.assertEqual(completed.returncode, returncode, details)
    case.assertEqual(completed.stdout, stdout, details)
    case.assertEqual(completed.stderr, "", details)


class BaseConverterContract:
    """三种语言共享的 CLI 合约；混入具体 TestCase 后按语言运行。"""

    exercise_id = ""
    exercise: ExerciseRunner

    @classmethod
    def setUpClass(cls) -> None:
        cls.exercise = ExerciseRunner(cls.exercise_id)
        cls.addClassCleanup(cls.exercise.close)

    def test_valid_integer_and_fraction_conversions(self) -> None:
        cases = [
            ("0", "10", "16", "0\n"),
            ("255", "10", "16", "FF\n"),
            ("FF", "16", "10", "255\n"),
            ("ff", "16", "10", "255\n"),
            ("100110", "3", "16", "FF\n"),
            ("-123", "10", "2", "-1111011\n"),
            ("+FF", "16", "10", "255\n"),
            ("0.5", "10", "2", "0.1\n"),
            ("10.5", "10", "16", "A.8\n"),
            ("-0.5", "10", "2", "-0.1\n"),
            (".5", "10", "2", "0.1\n"),
            ("5.", "10", "2", "101\n"),
            # 循环小数与极小数：三语都要求精确有理数，浮点实现在这里会漂移
            ("0.1", "10", "2", "0.000110011001100\n"),
            ("-0.1", "10", "2", "-0.000110011001100\n"),
            ("0.1", "10", "3", "0.002200220022002\n"),
            ("0.0000000000001", "10", "2", "0.000000000000000\n"),
            ("0.0000000000001", "10", "10", "0.0000000000001\n"),
            ("-0", "10", "2", "0\n"),
            ("9007199254740993", "10", "16", "20000000000001\n"),
            ("20000000000001", "16", "10", "9007199254740993\n"),
            ("Z", "36", "10", "35\n"),
            ("35", "10", "36", "Z\n"),
            (" 255 ", "10", "16", "FF\n"),
        ]
        for number, source, target, expected in cases:
            with self.subTest(number=number, source=source, target=target):
                assert_process(
                    self, self.exercise, number, source, target, stdout=expected
                )

    def test_invalid_numbers_have_exit_code_one(self) -> None:
        cases = ["2", "12G", "", "+", "-", ".", "-.", "+.", "1..2", "++1", "--1", "1 2"]
        for number in cases:
            with self.subTest(number=number):
                source, target = ("2", "10") if number == "2" else ("16", "10")
                assert_process(
                    self,
                    self.exercise,
                    number,
                    source,
                    target,
                    stdout="ERROR: Invalid input!\n",
                    returncode=1,
                )

    def test_non_decimal_base_arguments_have_exit_code_two(self) -> None:
        for bad_base in [
            "0x10",
            "16.0",
            "1_6",
            "16abc",
            " 16",
            "",
            "+16",
            "-16",
            "1e1",
        ]:
            with self.subTest(bad_base=bad_base):
                assert_process(
                    self,
                    self.exercise,
                    "255",
                    bad_base,
                    "2",
                    stdout="ERROR: Invalid base!\n",
                    returncode=2,
                )

    def test_out_of_range_bases_have_exit_code_two(self) -> None:
        for source, target in [
            ("0", "10"),
            ("1", "10"),
            ("37", "10"),
            ("99", "10"),
            ("10", "1"),
            ("10", "37"),
            # 2^32 + 10：防止 64 位平台上 strtol -> int 截断回绕成 10
            ("4294967306", "10"),
            ("10", "4294967306"),
        ]:
            with self.subTest(source=source, target=target):
                assert_process(
                    self,
                    self.exercise,
                    "255",
                    source,
                    target,
                    stdout="ERROR: Invalid base!\n",
                    returncode=2,
                )
