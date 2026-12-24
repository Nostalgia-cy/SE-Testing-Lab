"""Mode is immutable and --mode is only accepted by init (req 1,2,3)."""
from regression_support import PASS_REGRESSION_COMMAND, RunnerCase


class ModeImmutabilityTest(RunnerCase):
    def test_reinit_rejected_even_when_mode_given(self):
        self.init_tdd()
        self.assertEqual(self.read_state().get("mode"), "tdd")
        self.requirements()
        before = self.read_state()

        self.run_cli("init", "--evidence", self.evidence, "--workspace", self.workspace,
                     "--mode", "regression", "--command", *PASS_REGRESSION_COMMAND,
                     expect_rc=2)
        self.assertEqual(self.read_state(), before)

        self.run_cli("init", "--evidence", self.evidence, "--workspace", self.workspace,
                     "--command", *PASS_REGRESSION_COMMAND, expect_rc=2)
        self.assertEqual(self.read_state(), before)

    def test_non_init_actions_reject_mode_flag(self):
        self.init_tdd()
        self.assertEqual(self.read_state().get("mode"), "tdd")
        before = self.read_state()
        raw = self.tmp / "handoff-raw.txt"
        raw.write_text("handoff body", encoding="utf-8")
        attempts = [
            ["requirements", "--evidence", self.evidence, "--note", "ok", "--mode", "tdd"],
            ["status", "--evidence", self.evidence, "--mode", "tdd"],
            ["report", "--evidence", self.evidence, "--mode", "tdd"],
            ["handoff", "--evidence", self.evidence, "--file", raw, "--note", "ok",
             "--mode", "tdd"],
        ]
        for args in attempts:
            with self.subTest(action=args[0]):
                self.run_cli(*args, expect_rc=2)
                self.assertEqual(self.read_state(), before)

        # The run is still usable: requirements can be approved without --mode.
        self.requirements()
        self.assertEqual(self.read_state()["stage"], "requirements")

    def test_regression_action_rejects_mode_flag_without_executing(self):
        self.init_regression()
        self.requirements()
        before = self.read_state()

        self.run_cli("regression", "--evidence", self.evidence, "--mode", "regression",
                     expect_rc=2)
        self.assertEqual(self.read_state(), before)
        self.assertEqual(self.exec_events(), [])
        self.assertEqual(list(self.evidence.glob("*-regression.*")), [])
        self.assertEqual(self.read_state()["runs"], 0)

    def test_tdd_run_cannot_switch_to_regression(self):
        self.init_tdd()
        self.assertEqual(self.read_state().get("mode"), "tdd")
        self.requirements()
        before = self.read_state()

        self.run_cli("regression", "--evidence", self.evidence, "--mode", "regression",
                     expect_rc=2)
        self.assertEqual(self.read_state(), before)
        self.assertEqual(self.exec_events(), [])
        self.assertEqual(list(self.evidence.glob("*-regression.*")), [])

        # Still a TDD run: red works.
        self.red()
        state = self.read_state()
        self.assertEqual(state["stage"], "red-review")
        self.assertEqual(state["mode"], "tdd")
