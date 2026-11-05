"""c-hello 的独立合约测试。"""

import unittest

from exercises._support import ExerciseRunner, assert_process


class CHelloTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.exercise = ExerciseRunner("c-hello")
        cls.addClassCleanup(cls.exercise.close)

    def test_exact_greeting(self):
        assert_process(self, self.exercise, stdout="Hello, C!\n")


if __name__ == "__main__":
    unittest.main()
