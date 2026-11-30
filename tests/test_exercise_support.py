"""跨语言测试辅助器的模式选择与错误处理。"""

import os
import unittest
from unittest import mock

from exercises._support import ExerciseRunner


class ExerciseSupportTest(unittest.TestCase):
    def test_default_mode_selects_learner_stub(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("EXERCISE_MODE", None)
            runner = ExerciseRunner("js-hello")
        self.assertEqual(runner.mode, "learner")
        self.assertTrue(runner.source.as_posix().endswith("exercises/js-hello/stub.js"))

    def test_reference_mode_selects_reference_source(self):
        with mock.patch.dict(os.environ, {"EXERCISE_MODE": "reference"}):
            runner = ExerciseRunner("python-base-converter")
        self.assertEqual(runner.mode, "reference")
        self.assertTrue(runner.source.as_posix().endswith("python/base_converter.py"))

    def test_invalid_mode_fails_fast(self):
        with mock.patch.dict(os.environ, {"EXERCISE_MODE": "unexpected"}):
            with self.assertRaisesRegex(RuntimeError, "EXERCISE_MODE"):
                ExerciseRunner("js-hello")

    def test_run_timeout_raises_actionable_runtime_error(self):
        import subprocess

        with mock.patch.dict(os.environ, {"EXERCISE_MODE": "reference"}):
            runner = ExerciseRunner("python-hello")
        with mock.patch(
            "exercises._support.subprocess.run",
            side_effect=subprocess.TimeoutExpired(["python"], 10),
        ):
            with self.assertRaisesRegex(RuntimeError, "python-hello.*运行超时"):
                runner.run()

    def test_run_passes_utf8_env_to_child_process(self):
        import subprocess

        with mock.patch.dict(os.environ, {"EXERCISE_MODE": "reference"}):
            runner = ExerciseRunner("python-hello")
        with mock.patch(
            "exercises._support.subprocess.run",
            return_value=subprocess.CompletedProcess([], 0, "", ""),
        ) as run:
            runner.run()
        env = run.call_args.kwargs["env"]
        self.assertEqual(env["PYTHONUTF8"], "1")
        self.assertEqual(env["PYTHONIOENCODING"], "utf-8")

    def test_compile_failure_cleans_up_temp_directory(self):
        import subprocess
        from pathlib import Path

        created_dirs: list[Path] = []
        real_tmp = __import__("tempfile").TemporaryDirectory

        def spy_tmp(*args, **kwargs):
            td = real_tmp(*args, **kwargs)
            created_dirs.append(Path(td.name))
            return td

        with (
            mock.patch.dict(os.environ, {"EXERCISE_MODE": "learner"}),
            mock.patch("exercises._support.tempfile.TemporaryDirectory", side_effect=spy_tmp),
            mock.patch(
                "exercises._support.subprocess.run",
                return_value=subprocess.CompletedProcess([], 1, "", "syntax error"),
            ),
        ):
            with self.assertRaisesRegex(RuntimeError, "编译.*失败"):
                ExerciseRunner("c-hello")
        self.assertEqual(len(created_dirs), 1)
        self.assertFalse(created_dirs[0].exists())


if __name__ == "__main__":
    unittest.main()
