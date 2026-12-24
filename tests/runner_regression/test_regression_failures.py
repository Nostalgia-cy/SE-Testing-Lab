"""Timeout/launch failure and frozen-test integrity for regression (req 6,7)."""
import sys

from regression_support import ROLES, SLEEP_COMMAND, RunnerCase


class RegressionFailureTest(RunnerCase):
    def test_timeout_blocks_and_cannot_be_signed(self):
        self.init_regression(command=SLEEP_COMMAND, timeout=1)
        self.requirements()
        self.regression()
        state = self.read_state()
        self.assertEqual(state["stage"], "blocked")
        self.assertEqual(state["runs"], 1)
        events = self.exec_events(phase="regression")
        self.assertEqual(len(events), 1)
        self.assertTrue(events[0]["timeout"])
        self.assertIsNone(events[0]["exit_code"])

        before = self.read_state()
        self.deliver("tester", expect_rc=2)
        self.finalize(expect_rc=2)
        self.assertEqual(self.read_state(), before)
        self.assertFalse(before.get("finalized", False))

    def test_launch_failure_blocks_and_cannot_be_signed(self):
        self.init_regression(command=["runner-regression-missing-exe-9f3a"])
        self.requirements()
        self.regression()
        state = self.read_state()
        self.assertEqual(state["stage"], "blocked")
        events = self.exec_events(phase="regression")
        self.assertEqual(len(events), 1)
        self.assertTrue(events[0].get("launch_error"))
        self.assertFalse(events[0]["timeout"])

        before = self.read_state()
        self.deliver("tester", expect_rc=2)
        self.finalize(expect_rc=2)
        self.assertEqual(self.read_state(), before)
        self.assertFalse(before.get("finalized", False))

    def test_tests_changed_during_regression_blocks(self):
        tamper = [
            sys.executable, "-c",
            "from pathlib import Path; "
            "Path('tests/test_sample.py').write_text('tampered', encoding='utf-8')",
        ]
        self.init_regression(command=tamper)
        self.requirements()
        self.regression()
        state = self.read_state()
        self.assertEqual(state["stage"], "blocked")
        self.assertEqual(len(self.exec_events(phase="regression")), 1)
        self.assertEqual(
            (self.workspace / "tests" / "test_sample.py").read_text(encoding="utf-8"),
            "tampered",
        )

        before = self.read_state()
        self.deliver("tester", expect_rc=2)
        self.finalize(expect_rc=2)
        self.assertEqual(self.read_state(), before)
        self.assertFalse(before.get("finalized", False))

    def test_finalize_rejects_tests_changed_after_pass(self):
        self.init_regression()
        self.requirements()
        self.regression()
        for role in ROLES:
            self.deliver(role)

        (self.workspace / "tests" / "test_sample.py").write_text(
            "changed after pass", encoding="utf-8")
        before = self.read_state()
        rejections = self.rejection_count()
        proc = self.finalize(expect_rc=2)
        self.assertIn("Frozen tests changed", proc.stderr)
        self.assertEqual(self.read_state(), before)
        self.assertFalse(self.read_state().get("finalized", False))
        self.assertEqual(self.rejection_count(), rejections + 1)

    def test_regression_rejects_pre_existing_frozen_hash_mismatch(self):
        self.init_regression()
        self.requirements()
        state = self.read_state()
        state["test_hashes"] = {"ghost_test.py": "0" * 64}
        self.write_state(state)
        before = self.read_state()
        rejections = self.rejection_count()

        proc = self.regression(expect_rc=2)
        self.assertIn("Frozen tests changed", proc.stderr)
        self.assertEqual(self.read_state(), before)
        self.assertEqual(self.exec_events(), [])
        self.assertEqual(self.rejection_count(), rejections + 1)
        self.assertEqual(list(self.evidence.glob("*-regression.*")), [])
        self.assertEqual(self.read_state()["runs"], 0)

    def test_regression_rejects_empty_tests_dir(self):
        self.init_regression(sample_test=False)
        self.requirements()
        before = self.read_state()
        rejections = self.rejection_count()

        proc = self.regression(expect_rc=2)
        self.assertIn("No test files found", proc.stderr)
        self.assertEqual(self.read_state(), before)
        self.assertEqual(self.exec_events(), [])
        self.assertEqual(self.rejection_count(), rejections + 1)
        self.assertEqual(list(self.evidence.glob("*-regression.*")), [])
        self.assertEqual(self.read_state()["runs"], 0)
