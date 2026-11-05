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


if __name__ == "__main__":
    unittest.main()
