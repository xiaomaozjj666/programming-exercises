"""js-base-converter 的独立合约测试。"""

import unittest

from exercises._support import BaseConverterContract


class JavaScriptBaseConverterTest(BaseConverterContract, unittest.TestCase):
    exercise_id = "js-base-converter"


if __name__ == "__main__":
    unittest.main()
