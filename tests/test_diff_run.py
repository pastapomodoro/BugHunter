import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = (Path(__file__).resolve().parents[1]
          / "skills/bug-bounty-recon/scripts/diff_run.py")


class DiffRunTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.prev = Path(tmp.name, "prev")
        self.curr = Path(tmp.name, "curr")
        self.curr.mkdir()

    def run_diff(self, *args):
        return subprocess.run([sys.executable, str(SCRIPT), *map(str, args)],
                              capture_output=True, text=True, timeout=30)

    def test_prints_only_new_lines_per_file(self):
        self.prev.mkdir()
        (self.prev / "subs.txt").write_text("a.example.com\nb.example.com\n")
        (self.prev / "live.txt").write_text("https://a.example.com\n")
        # Reordered, with a blank line: neither counts as a change.
        (self.curr / "subs.txt").write_text(
            "c.example.com\n\nb.example.com\na.example.com\n")
        (self.curr / "live.txt").write_text("https://a.example.com\n")

        result = self.run_diff("--prev", self.prev, "--curr", self.curr)

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            [line for line in result.stdout.splitlines() if line],
            ["== subs.txt (+1 new, 3 total) ==", "c.example.com",
             "== live.txt (+0 new, 1 total) =="])
        self.assertIn("1 new since previous run", result.stderr)

    def test_missing_previous_run_is_baseline(self):
        (self.curr / "subs.txt").write_text("b.example.com\na.example.com\n")

        result = self.run_diff("--prev", self.prev, "--curr", self.curr)

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            [line for line in result.stdout.splitlines() if line],
            ["== subs.txt (baseline, 2 total) ==",
             "a.example.com", "b.example.com"])
        self.assertIn("treating as baseline", result.stderr)
        self.assertIn("2 baseline", result.stderr)

    def test_empty_previous_argument_is_baseline(self):
        (self.curr / "subs.txt").write_text("a.example.com\n")

        result = self.run_diff("--prev", "", "--curr", self.curr)

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("== subs.txt (baseline, 1 total) ==", result.stdout)
        self.assertNotIn("not found", result.stderr)

    def test_missing_current_run_exits_non_zero(self):
        result = self.run_diff("--curr", self.curr / "missing")

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("current run directory not found", result.stderr)


if __name__ == "__main__":
    unittest.main()
