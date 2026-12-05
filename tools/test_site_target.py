"""Tests for tools/site_target.py. Run: python3 -m unittest tools/test_site_target.py"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import site_target  # noqa: E402

TARGETS = json.loads((Path(__file__).resolve().parent.parent / "site-targets.json").read_text())["targets"]


def server(url):
    return {"command": "npx", "env": {"WP_API_URL": url + "/wp-json/mcp/novamira"}}


LIVE = {"novamira-potomac-laser-co": server("https://www.potomac-laser.com")}
STAGING = {"novamira-potomac-laser-staging": server("https://wptest.potomac-laser.com")}


class CheckTests(unittest.TestCase):
    def test_live_line_with_live_server_passes(self):
        result = site_target.check(TARGETS, "live", LIVE)
        self.assertEqual(result["tool"], "mcp__novamira-potomac-laser-co__mcp-adapter-execute-ability")

    def test_staging_line_with_staging_server_passes(self):
        result = site_target.check(TARGETS, "staging", STAGING, home="https://wptest.potomac-laser.com/")
        self.assertEqual(result["site_url"], "https://wptest.potomac-laser.com")

    def test_staging_line_refuses_live_server_alongside(self):
        with self.assertRaisesRegex(site_target.TargetError, "also configures novamira-potomac-laser-co"):
            site_target.check(TARGETS, "staging", {**STAGING, **LIVE})

    def test_live_line_refuses_missing_server(self):
        with self.assertRaisesRegex(site_target.TargetError, "does not configure"):
            site_target.check(TARGETS, "live", {})

    def test_server_pointed_at_wrong_site_fails(self):
        crossed = {"novamira-potomac-laser-staging": server("https://www.potomac-laser.com")}
        with self.assertRaisesRegex(site_target.TargetError, "expected https://wptest"):
            site_target.check(TARGETS, "staging", crossed)

    def test_home_url_mismatch_fails(self):
        with self.assertRaisesRegex(site_target.TargetError, "wrong site"):
            site_target.check(TARGETS, "staging", STAGING, home="https://www.potomac-laser.com")

    def test_unrelated_localhost_server_is_ignored(self):
        extra = {"novamira-localhost": server("http://localhost:8080")}
        site_target.check(TARGETS, "live", {**LIVE, **extra})


class ResolveLineTests(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.root = Path(self.dir.name)
        self.git("init", "-q", "-b", "main")
        self.commit("base")

    def tearDown(self):
        self.dir.cleanup()

    def git(self, *args):
        subprocess.run(["git", "-C", str(self.root), "-c", "user.name=t", "-c", "user.email=t@t", *args],
                       check=True, capture_output=True)

    def commit(self, msg):
        self.git("commit", "-q", "--allow-empty", "-m", msg)

    def test_named_branches(self):
        self.assertEqual(site_target.resolve_line(self.root, "main", TARGETS), "live")
        self.assertEqual(site_target.resolve_line(self.root, "staging", TARGETS), "staging")

    def test_branch_off_staging_is_staging(self):
        self.git("checkout", "-q", "-b", "staging")
        self.commit("staging work")
        self.git("checkout", "-q", "-b", "build/x")
        self.assertEqual(site_target.resolve_line(self.root, "build/x", TARGETS), "staging")

    def test_branch_off_main_is_live(self):
        self.git("branch", "staging")
        self.git("checkout", "-q", "-b", "build/y")
        self.commit("live work")
        self.assertEqual(site_target.resolve_line(self.root, "build/y", TARGETS), "live")


if __name__ == "__main__":
    unittest.main()
