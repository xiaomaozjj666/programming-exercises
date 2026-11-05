"""python-base-converter 的独立合约测试。"""

import unittest

from exercises._support import BaseConverterContract


class PythonBaseConverterTest(BaseConverterContract, unittest.TestCase):
    exercise_id = "python-base-converter"


if __name__ == "__main__":
    unittest.main()
