"""统一 runner 的参数、环境隔离和真实单题 smoke 测试。"""

import io
import subprocess
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest import mock

import run_exercise


class RunnerTest(unittest.TestCase):
    def test_list_shows_all_exercises_without_running_tests(self):
        output = io.StringIO()
        with mock.patch("run_exercise.run_exercises") as run, redirect_stdout(output):
            result = run_exercise.main(["--list"])
        self.assertEqual(result, 0)
        run.assert_not_called()
        self.assertIn("c-hello", output.getvalue())
        self.assertIn("共 8 题", output.getvalue())

    def test_unknown_id_returns_two_before_running(self):
        errors = io.StringIO()
        with mock.patch("run_exercise.run_exercises") as run, redirect_stderr(errors):
            result = run_exercise.main(["unknown"])
        self.assertEqual(result, 2)
        run.assert_not_called()
        self.assertIn("未知练习 ID", errors.getvalue())

    def test_missing_selection_is_a_usage_error(self):
        with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as raised:
            run_exercise.main([])
        self.assertEqual(raised.exception.code, 2)

    def test_all_and_ids_are_mutually_exclusive(self):
        with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as raised:
            run_exercise.main(["--all", "c-hello"])
        self.assertEqual(raised.exception.code, 2)

    def test_reference_mode_is_passed_to_child_environment(self):
        output = io.StringIO()
        with (
            mock.patch(
                "run_exercise.subprocess.run",
                return_value=subprocess.CompletedProcess([], 0),
            ) as run,
            redirect_stdout(output),
        ):
            failures = run_exercise.run_exercises(["c-hello"], reference=True)
        self.assertEqual(failures, [])
        command = run.call_args.args[0]
        self.assertEqual(command[:3], [sys.executable, "-m", "unittest"])
        self.assertEqual(command[3], "exercises.test_c_hello")
        self.assertEqual(run.call_args.kwargs["env"]["EXERCISE_MODE"], "reference")

    def test_learner_mode_and_failures_are_aggregated(self):
        output = io.StringIO()
        with (
            mock.patch(
                "run_exercise.subprocess.run",
                side_effect=[
                    subprocess.CompletedProcess([], 1),
                    subprocess.CompletedProcess([], 0),
                ],
            ) as run,
            redirect_stdout(output),
        ):
            failures = run_exercise.run_exercises(["c-hello", "cpp-hello"])
        self.assertEqual(failures, ["c-hello"])
        self.assertEqual(run.call_args.kwargs["env"]["EXERCISE_MODE"], "learner")
        self.assertIn("通过 1/2 题", output.getvalue())

    def test_real_single_reference_exercise(self):
        output = io.StringIO()
        with redirect_stdout(output):
            result = run_exercise.main(["c-hello", "--reference"])
        self.assertEqual(result, 0)
        self.assertIn("通过 1/1 题", output.getvalue())

    def test_duplicate_ids_are_deduplicated_preserving_order(self):
        with mock.patch("run_exercise.run_exercises", return_value=[]) as run:
            result = run_exercise.main(["cpp-hello", "c-hello", "cpp-hello"])
        self.assertEqual(result, 0)
        run.assert_called_once_with(["cpp-hello", "c-hello"], reference=False)

    def test_list_includes_language_and_difficulty_columns(self):
        output = io.StringIO()
        with redirect_stdout(output):
            result = run_exercise.main(["--list"])
        text = output.getvalue()
        self.assertEqual(result, 0)
        self.assertIn("语言", text)
        self.assertIn("JavaScript", text)
        self.assertIn("进阶", text)

    def test_learner_failure_prints_hints_guidance_and_sets_utf8_env(self):
        output = io.StringIO()
        with (
            mock.patch(
                "run_exercise.subprocess.run",
                return_value=subprocess.CompletedProcess([], 1),
            ) as run,
            redirect_stdout(output),
        ):
            failures = run_exercise.run_exercises(["c-hello"], reference=False)
        self.assertEqual(failures, ["c-hello"])
        env = run.call_args.kwargs["env"]
        self.assertEqual(env["PYTHONUTF8"], "1")
        self.assertEqual(env["PYTHONIOENCODING"], "utf-8")
        self.assertIn("exercises/c-hello/hints.md", output.getvalue())

    def test_keyboard_interrupt_exits_with_130(self):
        errors = io.StringIO()
        with (
            mock.patch("run_exercise.run_exercises", side_effect=KeyboardInterrupt),
            redirect_stderr(errors),
        ):
            result = run_exercise.main(["c-hello"])
        self.assertEqual(result, 130)
        self.assertIn("已中断", errors.getvalue())


if __name__ == "__main__":
    unittest.main()
