"""确保所有起步骨架可被对应工具链加载，而非仅有占位文件。"""

import os
import subprocess
import unittest
from unittest import mock

from exercises._support import ExerciseRunner
from exercises.catalog import load_catalog


class StubPreparationTest(unittest.TestCase):
    def test_every_stub_compiles_or_parses(self):
        exercises = load_catalog()
        self.assertEqual(len(exercises), 8)
        with mock.patch.dict(os.environ, {"EXERCISE_MODE": "learner"}):
            for exercise in exercises:
                with self.subTest(exercise=exercise["id"]):
                    runner = ExerciseRunner(exercise["id"])
                    self.addCleanup(runner.close)
                    if runner.source.suffix == ".js":
                        completed = subprocess.run(
                            [runner.command[0], "--check", str(runner.source)],
                            capture_output=True,
                            text=True,
                            encoding="utf-8",
                            timeout=10,
                            check=False,
                        )
                        self.assertEqual(completed.returncode, 0, completed.stderr)
                    elif runner.source.suffix == ".py":
                        compile(
                            runner.source.read_text(encoding="utf-8"),
                            str(runner.source),
                            "exec",
                        )


if __name__ == "__main__":
    unittest.main()
