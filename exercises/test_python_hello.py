"""python-hello 的独立合约测试。"""

import importlib.util
import io
import unittest
from contextlib import redirect_stdout

from exercises._support import ExerciseRunner, assert_process


class PythonHelloTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.exercise = ExerciseRunner("python-hello")
        cls.addClassCleanup(cls.exercise.close)

    def test_exact_greeting(self):
        assert_process(self, self.exercise, stdout="Hello, project!\n")

    def test_import_has_no_output_and_exports_main(self):
        output = io.StringIO()
        spec = importlib.util.spec_from_file_location(
            "learner_python_hello", self.exercise.source
        )
        self.assertIsNotNone(spec)
        module = importlib.util.module_from_spec(spec)
        with redirect_stdout(output):
            spec.loader.exec_module(module)
        self.assertEqual(output.getvalue(), "")
        self.assertTrue(callable(module.main))


if __name__ == "__main__":
    unittest.main()
