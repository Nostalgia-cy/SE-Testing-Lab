"""Exercise failed evidence handoffs in temporary directories, without a DSH account."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import check_evidence


ROOT = Path(__file__).resolve().parents[2]
RUNNER = ROOT / "agent-team/evidence_runner.py"
SPEC = importlib.util.spec_from_file_location("capture", ROOT / "records/capture.py")
capture = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(capture)


class FailureTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.export = self.root / "export.md"
        self.manifest = self.root / "manifest.json"
        self.manifest.write_text(json.dumps([str(self.export)]), encoding="utf-8")

    def capture_failure(self, source, timeout, expected, status):
        dest = self.root / "raw"
        result = capture.capture(dest, ROOT, [sys.executable, "-B", "-c", source], timeout)
        self.assertEqual(result, expected)
        meta = json.loads((dest / "command.json").read_text(encoding="utf-8"))
        self.assertEqual(meta["status"], status)
        self.assertEqual(meta["exit_code"], expected if status == "failed" else None)
        self.assertEqual((dest / "stdout.txt").read_text().strip(), "partial")
        self.assertEqual((dest / "stderr.txt").read_text().strip(), "diagnostic")

    def test_nonzero_preserves_output(self):
        self.capture_failure("import sys; print('partial'); print('diagnostic', file=sys.stderr); "
                             "sys.exit(7)", 20, 7, "failed")

    def test_timeout_preserves_flushed_output(self):
        self.capture_failure("import time, sys; print('partial', flush=True); "
                             "print('diagnostic', file=sys.stderr, flush=True); time.sleep(30)",
                             5, 124, "timeout")

    def rejected(self):
        # Seed only the delivery stage of a synthetic run. Never update a real session.
        state = self.root / "state.json"
        state.write_text(json.dumps({"stage": "human-review", "retries": 0, "deliveries": {},
                                     "workspace": str(self.root), "evidence": str(self.root)}),
                         encoding="utf-8")
        before = state.read_bytes()
        result = subprocess.run(
            [sys.executable, "-B", str(RUNNER), "deliver", "--role", "tester",
             "--file", str(self.manifest), "--evidence", str(self.root)],
            capture_output=True, timeout=30)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(state.read_bytes(), before)
        log = (self.root / "events.jsonl").read_text(encoding="utf-8").splitlines()
        event = json.loads(log[-1])
        self.assertEqual((event["kind"], event["action"]), ("rejection", "deliver"))
        return event["reason"]

    def test_missing_export(self):
        self.assertIn("Missing or empty artifact", self.rejected())

    def test_empty_export(self):
        self.export.touch()
        self.assertIn("Missing or empty artifact", self.rejected())

    def test_incomplete_manifest(self):
        self.manifest.write_text("[", encoding="utf-8")
        self.assertTrue(self.rejected())

    def test_unredacted_example_is_flagged_after_capture(self):
        dest = self.root / "raw"
        cmd = [sys.executable, "-B", "-c", "print('api_key=' + 'synthetic-value-only')"]
        self.assertEqual(capture.capture(dest, ROOT, cmd, 20), 0)
        output = (dest / "stdout.txt").read_text(encoding="utf-8")
        self.assertIn("assignment", check_evidence.kinds(output))
