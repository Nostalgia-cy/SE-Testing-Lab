"""Isolated SEC-02 checks using synthetic values only."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import subprocess
import tempfile
import unittest

import check_evidence as audit


class ReviewTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.git("init", "-q")
        self.write(".gitignore", "deploy/.local/\napp/script/xaccount\nrecords/**/raw/\nagent-team/.runtime/\n")
        self.write("deploy/README.md", "No secrets in this document.\n")
        self.commit()

    def write(self, path, text):
        f = self.root / path
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text, encoding="utf-8")

    def git(self, *args):
        subprocess.run(["git", *args], cwd=self.root, check=True, capture_output=True)

    def commit(self):
        self.git("add", "-A")
        self.git("-c", "user.name=Fixture", "-c", "user.email=local@example.invalid",
                 "-c", "commit.gpgSign=false", "commit", "-qm", "fixture")

    def run_review(self):
        output = StringIO()
        with redirect_stdout(output):
            code = audit.review(self.root)
        return code, output.getvalue()

    def test_ignored_local_files_and_uncommitted_changes(self):
        self.write("deploy/.local/core.env", "password=synthetic-untracked-value")
        self.write("deploy/README.md", "password=synthetic-uncommitted-value")
        self.assertEqual(self.run_review()[0], 0)

    def test_location_without_content(self):
        sample = "synthetic-value-never-publish"
        for prefix in ('"password": "', "Authorization: Bearer ", "api_key=", "access_token: "):
            with self.subTest(prefix=prefix):
                self.write("records/session.md", "one\n" + prefix + sample + '"')
                self.commit()
                code, output = self.run_review()
                self.assertEqual(code, 1)
                self.assertIn("records/session.md:2", output)
                self.assertNotIn(sample, output)

    def test_missing_ignore_rule(self):
        self.write(".gitignore", "deploy/.local/\n")
        self.commit()
        self.assertEqual(self.run_review()[0], 1)

    def test_tracked_private_file_even_if_empty(self):
        path = "records/sprint-2/E2/example/raw/data.txt"
        self.write(path, "")
        self.git("add", "-f", path)
        self.commit()
        self.assertEqual(self.run_review()[0], 1)

    def test_unreadable_export_requires_review(self):
        (self.root / "records").mkdir()
        (self.root / "records/session.md").write_bytes(b"\xff\xfe\x00")
        self.commit()
        self.assertEqual(self.run_review()[0], 1)

    def test_placeholder_and_dynamic_reference(self):
        self.assertFalse(audit.kinds('password=${LOCAL_PASSWORD}'))
        self.assertFalse(audit.kinds('Authorization: Bearer <token>'))

    def test_sensitive_shapes(self):
        for value in ("-----BEGIN " + "PRIVATE KEY-----", "https://user:example@host.invalid",
                      "ghp_" + "a" * 36, "sk-" + "s" * 32):
            self.assertTrue(audit.kinds(value))
