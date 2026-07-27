import unittest
import os
import tempfile
import json
import subprocess
import sys
import hashlib


TEST_DIR = os.path.dirname(__file__)
FIXTURES = os.path.join(TEST_DIR, "fixtures")
ROOT = os.path.join(TEST_DIR, "..")


def run_ctxpack(args: list[str], cwd: str = ROOT):
    cmd = [sys.executable, "ctxpack.py"] + args
    return subprocess.run(cmd, capture_output=True, text=True, cwd=cwd)


class TestScenarios(unittest.TestCase):
    maxDiff = None

    def test_empty_directory(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            mfile = os.path.join(tmpdir, "m.json")
            r = run_ctxpack(["--path", tmpdir, "--task", "test", "--budget", "1000", "--manifest", mfile])
            self.assertEqual(r.returncode, 0)
            self.assertTrue(os.path.exists(mfile))
            with open(mfile) as f:
                m = json.load(f)
            self.assertEqual(m["included"], [])
            self.assertEqual(m["excluded"], [])

    def test_binary_file_present(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            bin_path = os.path.join(tmpdir, "test.exe")
            with open(bin_path, "wb") as f:
                f.write(b"\x00\x01\x02\x03" * 100)
            r = run_ctxpack(["--path", tmpdir, "--task", "x", "--budget", "1000", "--manifest", os.path.join(tmpdir, "m.json")])
            self.assertEqual(r.returncode, 0)
            with open(os.path.join(tmpdir, "m.json")) as f:
                m = json.load(f)
            self.assertEqual(len(m["included"]), 0)
            self.assertIn("binary file", m["excluded"][0]["reason"])

    def test_manifest_schema(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            src = os.path.join(tmpdir, "hello.py")
            with open(src, "w") as f:
                f.write("print('hello')")
            r = run_ctxpack(["--path", tmpdir, "--task", "hello", "--budget", "100", "--manifest", os.path.join(tmpdir, "m.json")])
            self.assertEqual(r.returncode, 0)
            with open(os.path.join(tmpdir, "m.json")) as f:
                m = json.load(f)
            self.assertIn("budget", m)
            self.assertIn("used", m)
            self.assertIn("included", m)
            self.assertIn("excluded", m)
            for inc in m["included"]:
                self.assertIn("path", inc)
                self.assertIn("tokens", inc)
                self.assertIn("reason", inc)
            for exc in m["excluded"]:
                self.assertIn("path", exc)
                self.assertIn("reason", exc)

    def test_repeat_run_determinism(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            out1 = tempfile.mktemp(suffix=".md")
            out2 = tempfile.mktemp(suffix=".md")
            for fname in ["a.py", "b.py", "c.py"]:
                with open(os.path.join(tmpdir, fname), "w") as f:
                    f.write(f"# {fname}\nprint('hello')\n")
            r1 = run_ctxpack(["--path", tmpdir, "--task", "test", "--budget", "500", "--out", out1])
            r2 = run_ctxpack(["--path", tmpdir, "--task", "test", "--budget", "500", "--out", out2])
            self.assertEqual(r1.returncode, 0)
            self.assertEqual(r2.returncode, 0)
            with open(out1) as f:
                c1 = [l for l in f if not l.startswith("# Generated:")]
            with open(out2) as f:
                c2 = [l for l in f if not l.startswith("# Generated:")]
            self.assertEqual(c1, c2)
            os.unlink(out1)
            os.unlink(out2)

    def test_missing_path_cli(self):
        r = run_ctxpack(["--task", "x", "--budget", "100"])
        self.assertEqual(r.returncode, 1)
        self.assertIn("Error: --path is required", r.stderr)

    def test_invalid_budget_cli(self):
        r = run_ctxpack(["--path", ".", "--task", "x", "--budget", "abc"])
        self.assertEqual(r.returncode, 1)
        self.assertIn("Error: --budget must be a positive integer", r.stderr)

    def test_nonexistent_path_cli(self):
        r = run_ctxpack(["--path", "/nonexistent_dir_xyz", "--task", "x", "--budget", "100"])
        self.assertEqual(r.returncode, 2)
        self.assertIn("Error: path", r.stderr)

    def test_budget_one(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            with open(os.path.join(tmpdir, "hello.py"), "w") as f:
                f.write("x")
            r = run_ctxpack(["--path", tmpdir, "--task", "test", "--budget", "1"])
            self.assertEqual(r.returncode, 0)

    def test_single_file_larger_than_budget(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            with open(os.path.join(tmpdir, "big.txt"), "w") as f:
                f.write("hello world\n" * 200)
            r = run_ctxpack(["--path", tmpdir, "--task", "test", "--budget", "20"])
            self.assertEqual(r.returncode, 0)


if __name__ == "__main__":
    unittest.main()
