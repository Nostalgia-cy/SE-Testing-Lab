"""Delivery and finalize gates remain intact in regression mode (req 3,4)."""
from regression_support import ROLES, RunnerCase


class DeliveryGateTest(RunnerCase):
    def _passing_regression(self):
        self.init_regression()
        self.requirements()
        self.regression()
        self.assertEqual(self.read_state()["stage"], "human-review")

    def test_finalize_requires_all_three_roles(self):
        self._passing_regression()
        self.deliver("requirements")
        self.deliver("developer")
        before = self.read_state()
        self.assertEqual(set(before["deliveries"]), {"requirements", "developer"})
        rejections = self.rejection_count()

        self.finalize(expect_rc=2)
        self.assertEqual(self.read_state(), before)
        self.assertFalse(self.read_state().get("finalized", False))
        self.assertEqual(self.rejection_count(), rejections + 1)

    def test_finalize_rejects_changed_deliverable(self):
        self._passing_regression()
        for role in ROLES:
            self.deliver(role)
        artifact = self.workspace / "artifacts" / "developer-deliverable.md"
        artifact.write_text("# developer deliverable\n\nchanged after delivery\n",
                            encoding="utf-8")
        before = self.read_state()
        rejections = self.rejection_count()

        self.finalize(expect_rc=2)
        self.assertEqual(self.read_state(), before)
        self.assertFalse(self.read_state().get("finalized", False))
        self.assertEqual(self.rejection_count(), rejections + 1)

    def test_deliver_requires_human_review(self):
        self.init_regression()
        self.requirements()
        before = self.read_state()
        rejections = self.rejection_count()

        self.deliver("requirements", expect_rc=2)
        self.assertEqual(self.read_state(), before)
        self.assertEqual(self.read_state()["deliveries"], {})
        self.assertEqual(self.rejection_count(), rejections + 1)
