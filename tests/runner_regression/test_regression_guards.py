"""Regression mode refuses TDD shortcuts; stage and single-use guards (req 3,4,7)."""
from regression_support import RunnerCase, exit_command


class RegressionGuardTest(RunnerCase):
    def test_regression_mode_rejects_tdd_shortcuts(self):
        self.init_regression()
        self.assertEqual(self.read_state().get("mode"), "regression")
        self.requirements()
        before = self.read_state()
        attempts = [
            ("red", ["red", "--evidence", self.evidence]),
            ("confirm-red", ["confirm-red", "--evidence", self.evidence, "--note", "attempt"]),
            ("green", ["green", "--evidence", self.evidence]),
            ("retry", ["retry", "--evidence", self.evidence, "--note", "attempt"]),
        ]
        for action, args in attempts:
            with self.subTest(action=action):
                rejections = self.rejection_count()
                self.run_cli(*args, expect_rc=2)
                self.assertEqual(self.read_state(), before)
                self.assertEqual(self.rejection_count(), rejections + 1)
                self.assertEqual(self.exec_events(), [])
        self.assertEqual(list(self.evidence.glob("*-red.*")), [])
        self.assertEqual(list(self.evidence.glob("*-green.*")), [])

        # The run is still a valid regression run at requirements.
        self.regression()
        self.assertEqual(self.read_state()["stage"], "human-review")

    def test_regression_requires_approved_requirements(self):
        self.init_regression()
        before = self.read_state()
        rejections = self.rejection_count()

        self.regression(expect_rc=2)
        self.assertEqual(self.read_state(), before)
        self.assertEqual(self.rejection_count(), rejections + 1)
        self.assertEqual(self.exec_events(), [])
        self.assertEqual(list(self.evidence.glob("*-regression.*")), [])
        self.assertEqual(self.read_state()["runs"], 0)

    def test_regression_executes_only_once_per_run(self):
        self.init_regression()
        self.requirements()
        self.regression()
        before = self.read_state()
        self.assertEqual(before["stage"], "human-review")
        rejections = self.rejection_count()

        self.regression(expect_rc=2)
        self.assertEqual(self.read_state(), before)
        self.assertEqual(self.rejection_count(), rejections + 1)
        self.assertEqual(len(self.exec_events(phase="regression")), 1)
        self.assertEqual(list(self.evidence.glob("02-regression.*")), [])

    def test_failed_regression_cannot_rerun_or_retry(self):
        self.init_regression(command=exit_command(1))
        self.requirements()
        self.regression()
        state = self.read_state()
        self.assertEqual(state["stage"], "failed")
        self.assertEqual(state["runs"], 1)
        before = self.read_state()

        rejections = self.rejection_count()
        self.regression(expect_rc=2)
        self.assertEqual(self.read_state(), before)
        self.assertEqual(self.rejection_count(), rejections + 1)

        rejections = self.rejection_count()
        self.retry(expect_rc=2)
        after = self.read_state()
        self.assertEqual(after, before)
        self.assertEqual(self.rejection_count(), rejections + 1)
        self.assertEqual(after["retries"], 0)
        self.assertEqual(len(self.exec_events(phase="regression")), 1)
        self.assertEqual(list(self.evidence.glob("02-regression.*")), [])

    def test_failed_regression_cannot_be_signed_off(self):
        self.init_regression(command=exit_command(3))
        self.requirements()
        self.regression()
        state = self.read_state()
        self.assertEqual(state["stage"], "failed")
        events = self.exec_events(phase="regression")
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0]["exit_code"], 3)
        self.assertFalse(events[0]["timeout"])

        before = self.read_state()
        rejections = self.rejection_count()
        self.deliver("requirements", expect_rc=2)
        self.finalize(expect_rc=2)
        self.assertEqual(self.read_state(), before)
        self.assertFalse(before.get("finalized", False))
        self.assertEqual(before["deliveries"], {})
        self.assertEqual(self.rejection_count(), rejections + 2)
