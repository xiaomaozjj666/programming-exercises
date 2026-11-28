"""cpp-base-converter 的独立合约测试。"""

import unittest

from exercises._support import BaseConverterContract, assert_process


class CppBaseConverterTest(BaseConverterContract, unittest.TestCase):
    exercise_id = "cpp-base-converter"

    def test_long_long_overflow_is_invalid_input(self):
        assert_process(
            self,
            self.exercise,
            "9223372036854775808",
            "10",
            "10",
            stdout="ERROR: Invalid input!\n",
            returncode=1,
        )

    def test_interactive_eof_exits_with_code_one(self):
        result = self.exercise.run(stdin="")
        self.assertEqual(result.returncode, 1)


if __name__ == "__main__":
    unittest.main()
