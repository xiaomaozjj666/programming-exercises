"""c-char-counter 的独立合约测试。"""

import unittest

from exercises._support import ExerciseRunner, assert_process


class CCharCounterTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.exercise = ExerciseRunner("c-char-counter")
        cls.addClassCleanup(cls.exercise.close)

    def test_readme_example(self):
        assert_process(self, self.exercise, stdin="Hello 123\n", stdout="1 4 1 3 0\n")

    def test_crlf_line_ending_matches_lf(self):
        assert_process(self, self.exercise, stdin="Hello 123\r\n", stdout="1 4 1 3 0\n")

    def test_all_five_categories_and_tab(self):
        assert_process(self, self.exercise, stdin="Ab \t9!?\n", stdout="1 1 2 1 2\n")

    def test_empty_line(self):
        assert_process(self, self.exercise, stdin="\n", stdout="0 0 0 0 0\n")

    def test_only_first_line_is_counted(self):
        assert_process(self, self.exercise, stdin="A1\nzz\n", stdout="1 0 0 1 0\n")

    def test_buffer_limit_is_one_hundred_characters(self):
        assert_process(
            self, self.exercise, stdin="A" * 101 + "\n", stdout="100 0 0 0 0\n"
        )

    def test_eof_has_no_output_and_exit_code_one(self):
        assert_process(self, self.exercise, stdin="", stdout="", returncode=1)


if __name__ == "__main__":
    unittest.main()
