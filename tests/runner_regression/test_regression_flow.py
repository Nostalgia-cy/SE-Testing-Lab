"""Explicit regression mode: passing gate -> deliveries -> finalize (req 4,5,7,8)."""
from pathlib import Path

from regression_support import (
    MODE_REGRESSION_LINE,
    MODE_TDD_LINE,
    ROLES,
    RunnerCase,
)


class RegressionFlowTest(RunnerCase):
    def test_regression_full_flow_is_not_tdd(self):
        self.init_regression()
        state = self.read_state()
        self.assertEqual(state["mode"], "regression")
        self.assertEqual(state["stage"], "initialized")

        self.requirements()
        self.assertEqual(self.read_state()["stage"], "requirements")

        self.regression()
        state = self.read_state()
        self.assertEqual(state["stage"], "human-review")
        self.assertEqual(state["runs"], 1)

        events = self.exec_events()
        self.assertEqual(len(events), 1)
        event = events[0]
        self.assertEqual(event["kind"], "test")
        self.assertEqual(event["phase"], "regression")
        self.assertEqual(event["exit_code"], 0)
        self.assertFalse(event["timeout"])

        stdout_name = Path(event["stdout"]).name
        stderr_name = Path(event["stderr"]).name
        self.assertEqual(stdout_name, "01-regression.stdout.txt")
        self.assertEqual(stderr_name, "01-regression.stderr.txt")
        stdout_path = self.evidence / stdout_name
        stderr_path = self.evidence / stderr_name
        self.assertTrue(stdout_path.is_file())
        self.assertTrue(stderr_path.is_file())
        self.assertIn("REGRESSION-EXECUTED",
                      stdout_path.read_text(encoding="utf-8", errors="replace"))

        # The frozen command really ran with cwd = workspace.
        marker = self.workspace / "regression_ran.txt"
        self.assertTrue(marker.is_file())
        self.assertEqual(Path(marker.read_text(encoding="utf-8").strip()).resolve(),
                         self.workspace.resolve())

        self.report()
        lines = self.report_lines()
        self.assertIn(MODE_REGRESSION_LINE, lines)
        self.assertNotIn(MODE_TDD_LINE, lines)

        for role in ROLES:
            self.deliver(role)
        self.finalize()
        state = self.read_state()
        self.assertEqual(state["stage"], "ready-for-human")
        self.assertTrue(state["finalized"])

        lines = self.report_lines()
        self.assertIn(MODE_REGRESSION_LINE, lines)
        self.assertNotIn(MODE_TDD_LINE, lines)
