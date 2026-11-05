"""js-hello 的独立合约测试。"""

import unittest

from exercises._support import ExerciseRunner, assert_process


class JavaScriptHelloTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.exercise = ExerciseRunner("js-hello")
        cls.addClassCleanup(cls.exercise.close)

    def test_exact_greeting(self):
        assert_process(self, self.exercise, stdout="Hello, JavaScript!\n")


if __name__ == "__main__":
    unittest.main()
