import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = (Path(__file__).resolve().parents[1]
          / "skills/bug-bounty-recon/scripts/scope_filter.py")


class ScopeFilterTest(unittest.TestCase):
    def run_filter(self, scope, lines, exclude=""):
        with tempfile.TemporaryDirectory() as tmp:
            scope_file, out_file = Path(tmp, "scope.txt"), Path(tmp, "out.txt")
            scope_file.write_text(scope, encoding="utf-8")
            out_file.write_text(exclude, encoding="utf-8")
            return subprocess.run(
                [sys.executable, str(SCRIPT), "-s", str(scope_file),
                 "-x", str(out_file)],
                input="\n".join(lines) + "\n",
                capture_output=True, text=True, timeout=30)

    def assert_kept(self, expected, scope, lines, exclude=""):
        result = self.run_filter(scope, lines, exclude)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines(), expected)
        self.assertIn(
            f"scope: {len(expected)} kept, {len(lines) - len(expected)} dropped",
            result.stderr)

    def test_exact_host_does_not_include_subdomains(self):
        self.assert_kept(
            ["example.com", "https://EXAMPLE.com:8443/path"],
            "example.com\n",
            ["example.com", "https://EXAMPLE.com:8443/path",
             "www.example.com", "example.com.evil.net"])

    def test_wildcard_matches_subdomains_only(self):
        self.assert_kept(
            ["www.example.com", "https://a.b.example.com/x"],
            "*.example.com\n",
            ["www.example.com", "https://a.b.example.com/x",
             "example.com", "notexample.com", "www.example.com.evil.net"])

    def test_exclusions_win(self):
        self.assert_kept(
            ["www.example.com", "corp.example.com"],
            "*.example.com\nadmin.example.com\n",
            ["www.example.com", "admin.example.com", "corp.example.com",
             "vpn.corp.example.com"],
            exclude="admin.example.com\n*.corp.example.com\n")

    def test_cidr(self):
        self.assert_kept(
            ["192.0.2.10", "http://192.0.2.20:8080/", "2001:db8::1"],
            "192.0.2.0/24\n2001:db8::/32\n",
            ["192.0.2.10", "http://192.0.2.20:8080/", "2001:db8::1",
             "192.0.3.1", "192.0.2.130"],
            exclude="192.0.2.128/25\n")

    def test_userinfo_does_not_hide_real_host(self):
        self.assert_kept(
            ["https://user@example.com/"],
            "example.com\n",
            ["https://example.com@evil.net/",
             "https://example.com:443@evil.net/",
             "https://user@example.com/"])

    def test_backslash_is_rejected(self):
        self.assert_kept(
            [],
            "example.com\n",
            [r"https://evil.net\@example.com/",
             r"https://example.com\@evil.net/",
             r"https://example.com\path"])

    def test_empty_scope_exits_non_zero(self):
        for scope in ("", "\n# only a comment\n"):
            with self.subTest(scope=scope):
                result = self.run_filter(scope, ["example.com"])
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(result.stdout, "")
                self.assertIn("empty scope", result.stderr)

    def test_unsupported_rule_exits_non_zero(self):
        result = self.run_filter("*.example.com\n", ["a.example.com"],
                                 exclude="example.com/admin\n")
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")
        self.assertIn("unsupported rule", result.stderr)


if __name__ == "__main__":
    unittest.main()
