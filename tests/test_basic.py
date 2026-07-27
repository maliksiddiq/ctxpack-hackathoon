import unittest
import os
import tempfile
import subprocess
import sys


class TestBasic(unittest.TestCase):
    def setUp(self):
        self.fixtures = os.path.join(
            os.path.dirname(__file__), "fixtures"
        )

    def _run_ctxpack(self, args: list[str]):
        cmd = [sys.executable, "ctxpack.py"] + args
        result = subprocess.run(
            cmd, capture_output=True, text=True, cwd=os.path.join(os.path.dirname(__file__), "..")
        )
        return result

    def test_missing_path(self):
        result = self._run_ctxpack(["--task", "x", "--budget", "100"])
        self.assertEqual(result.returncode, 1)
        self.assertIn("Error: --path is required", result.stderr)

    def test_missing_task(self):
        result = self._run_ctxpack(["--path", ".", "--budget", "100"])
        self.assertEqual(result.returncode, 1)
        self.assertIn("Error: --task is required", result.stderr)

    def test_missing_budget(self):
        result = self._run_ctxpack(["--path", ".", "--task", "x"])
        self.assertEqual(result.returncode, 1)
        self.assertIn("Error: --budget is required", result.stderr)

    def test_invalid_budget(self):
        result = self._run_ctxpack(["--path", ".", "--task", "x", "--budget", "abc"])
        self.assertEqual(result.returncode, 1)
        self.assertIn("Error: --budget must be a positive integer", result.stderr)

    def test_nonexistent_path(self):
        result = self._run_ctxpack(["--path", "/nonexistent", "--task", "x", "--budget", "100"])
        self.assertEqual(result.returncode, 2)
        self.assertIn("Error: path", result.stderr)

    def test_empty_directory(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            result = self._run_ctxpack(["--path", tmpdir, "--task", "test", "--budget", "1000"])
            self.assertEqual(result.returncode, 0)


if __name__ == "__main__":
    unittest.main()
