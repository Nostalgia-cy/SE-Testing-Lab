"""TDD compatibility, legacy state, tdd-vs-regression guards and --mode parsing."""
from regression_support import (
    MODE_REGRESSION_LINE,
    MODE_TDD_LINE,
    ROLES,
    RunnerCase,
)


class TddCompatibilityTest(RunnerCase):
    def test_default_tdd_flow_still_works_and_reports_mode(self):
        self.init_tdd()
        state = self.read_state()
        self.assertEqual(state.get("mode"), "tdd")
        self.assertEqual(state["stage"], "initialized")

        self.requirements()
        self.red()
        state = self.read_state()
        self.assertEqual(state["stage"], "red-review")
        red_events = self.exec_events(phase="red")
        self.assertEqual(len(red_events), 1)
        self.assertNotEqual(red_events[0]["exit_code"], 0)

        self.confirm_red()
        self.assertEqual(self.read_state()["stage"], "red")
        (self.workspace / "impl.flag").write_text("implemented", encoding="utf-8")
        self.green()
        state = self.read_state()
        self.assertEqual(state["stage"], "human-review")
        green_events = self.exec_events(phase="green")
        self.assertEqual(len(green_events), 1)
        self.assertEqual(green_events[0]["exit_code"], 0)

        for role in ROLES:
            self.deliver(role)
        self.finalize()
        state = self.read_state()
        self.assertEqual(state["stage"], "ready-for-human")
        self.assertTrue(state["finalized"])
        lines = self.report_lines()
        self.assertIn(MODE_TDD_LINE, lines)
        self.assertNotIn(MODE_REGRESSION_LINE, lines)

    def test_legacy_state_without_mode_behaves_as_tdd(self):
        self.init_tdd()
        state = self.read_state()
        state.pop("mode", None)
        self.write_state(state)

        self.requirements()
        self.red()
        self.confirm_red()
        (self.workspace / "impl.flag").write_text("implemented", encoding="utf-8")
        self.green()
        self.assertEqual(self.read_state()["stage"], "human-review")

        before = self.read_state()
        rejections = self.rejection_count()
        self.regression(expect_rc=2)
        self.assertEqual(self.read_state(), before)
        self.assertEqual(self.rejection_count(), rejections + 1)
        self.assertEqual(self.exec_events(phase="regression"), [])

        self.report()
        lines = self.report_lines()
        self.assertIn(MODE_TDD_LINE, lines)
        self.assertNotIn(MODE_REGRESSION_LINE, lines)

    def test_empty_legacy_state_tdd_rejects_regression(self):
        self.init_tdd()
        state = self.read_state()
        state.pop("mode", None)
        self.write_state(state)
        self.requirements()
        before = self.read_state()
        rejections = self.rejection_count()

        self.regression(expect_rc=2)
        self.assertEqual(self.read_state(), before)
        self.assertEqual(self.rejection_count(), rejections + 1)
        self.assertEqual(self.exec_events(phase="regression"), [])
        self.assertEqual(list(self.evidence.glob("*-regression.*")), [])

        self.deliver("developer", expect_rc=2)
        self.assertEqual(self.read_state(), before)
        self.finalize(expect_rc=2)
        self.assertEqual(self.read_state(), before)

        self.report()
        lines = self.report_lines()
        self.assertIn(MODE_TDD_LINE, lines)
        self.assertNotIn(MODE_REGRESSION_LINE, lines)

    def test_tdd_rejects_regression_at_requirements_stage(self):
        self.init_tdd()
        self.assertEqual(self.read_state().get("mode"), "tdd")
        self.requirements()
        before = self.read_state()
        rejections = self.rejection_count()

        self.regression(expect_rc=2)
        self.assertEqual(self.read_state(), before)
        self.assertEqual(self.rejection_count(), rejections + 1)
        self.assertEqual(self.exec_events(phase="regression"), [])
        self.assertEqual(list(self.evidence.glob("*-regression.*")), [])

        self.deliver("requirements", expect_rc=2)
        self.assertEqual(self.read_state(), before)
        self.finalize(expect_rc=2)
        self.assertEqual(self.read_state(), before)

        self.report()
        lines = self.report_lines()
        self.assertIn(MODE_TDD_LINE, lines)
        self.assertNotIn(MODE_REGRESSION_LINE, lines)

    def test_invalid_mode_is_rejected_without_creating_run(self):
        self.init_run(mode="foo", sample_test=False, expect_rc=2)
        self.assertFalse((self.evidence / "state.json").exists())
        self.assertFalse((self.evidence / "report.md").exists())

    def test_explicit_tdd_mode_matches_default(self):
        self.init_run(mode="tdd")
        self.assertEqual(self.read_state().get("mode"), "tdd")
        self.requirements()
        self.red()
        self.assertEqual(self.read_state()["stage"], "red-review")
        self.confirm_red()
        (self.workspace / "impl.flag").write_text("implemented", encoding="utf-8")
        self.green()
        self.assertEqual(self.read_state()["stage"], "human-review")
        self.report()
        lines = self.report_lines()
        self.assertIn(MODE_TDD_LINE, lines)
        self.assertNotIn(MODE_REGRESSION_LINE, lines)
