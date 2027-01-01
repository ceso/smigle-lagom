# tests/test_next_version.py

import os
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / ".github/scripts/next_version.sh"
ENVIRONMENT = {
    **os.environ,
    "GIT_CONFIG_GLOBAL": os.devnull,
    "GIT_CONFIG_SYSTEM": os.devnull,
    "GIT_AUTHOR_NAME": "test",
    "GIT_AUTHOR_EMAIL": "test@example.org",
    "GIT_COMMITTER_NAME": "test",
    "GIT_COMMITTER_EMAIL": "test@example.org",
}


class NextVersionTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.repository = directory.name
        self.run_command("git", "init", "--quiet")
        self.commit("Initial commit")

    def run_command(self, *command):
        return subprocess.run(
            command, cwd=self.repository, env=ENVIRONMENT, check=True, capture_output=True, text=True
        ).stdout.strip()

    def commit(self, message):
        self.run_command("git", "commit", "--quiet", "--allow-empty", "--message", message)

    def version_after(self, *messages):
        self.run_command("git", "tag", "--annotate", "v1.2.3", "--message", "v1.2.3")
        for message in messages:
            self.commit(message)
        return self.run_command(SCRIPT)

    def test_first_version(self):
        self.assertEqual(self.run_command(SCRIPT), "v1.0.0")

    def test_nothing_new(self):
        self.assertEqual(self.version_after(), "")

    def test_minor(self):
        self.assertEqual(self.version_after("fix: a", "docs: b", "No type"), "v1.2.4")

    def test_feature(self):
        self.assertEqual(self.version_after("feature(css): a", "fix: b"), "v1.3.0")

    def test_major_with_exclamation_mark(self):
        self.assertEqual(self.version_after("fix(css)!: a", "feature: b"), "v2.0.0")

    def test_major_with_breaking_change_line(self):
        self.assertEqual(self.version_after("fix: a\n\nBREAKING CHANGE: rename b"), "v2.0.0")


if __name__ == "__main__":
    unittest.main()

# eof
