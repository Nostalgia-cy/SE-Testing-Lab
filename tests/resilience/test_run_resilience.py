"""Offline checks: never stop real containers in unit tests."""
import json
import unittest
from unittest.mock import patch

import run_resilience as rec


class RecoveryTests(unittest.TestCase):
    def setUp(self):
        self.commands = []
        self.fault = (504, "SIMULATION_TIMEOUT")
        self.total = 4
        self.codes = ["SIMULATION_TIMEOUT"] * 3
        self.error = None
        self.after = 7
        self.calls = 0

    def command(self, args, **kwargs):
        self.commands.append(args[1])
        return 0, "healthy", ""

    def request(self, url, *args, **kwargs):
        stopped = self.commands and "start" not in self.commands
        if url.endswith("/run"):
            self.calls += 1
            if stopped:
                status, code = self.fault
                return status, json.dumps({"error": {"code": code}}), 1, None
            data = {"runId": str(self.calls), "converged": True}
        elif "history?" in url:
            if stopped and self.error:
                raise self.error
            data = {
                "totalElements": self.total if stopped else self.after if self.commands else 1,
                "data": [{"runId": str(i + 2), "status": c, "errorCode": c}
                         for i, c in enumerate(self.codes)],
            }
        else:
            data = {}
        return 200, json.dumps(data), 1, None

    def check(self):
        with patch.object(rec, "run_cmd", self.command), patch.object(rec, "http_request", self.request), \
                patch.object(rec.time, "sleep"):
            return rec.run_rec01("http://test.invalid", "synthetic", "test")["passed"]

    def test_timeout(self):
        self.assertTrue(self.check())

    def test_unavailable(self):
        self.fault = (503, "SIMULATION_UNAVAILABLE")
        self.codes = [self.fault[1]] * 3
        self.assertTrue(self.check())

    def test_no_outage(self):
        self.fault = (200, None)
        self.assertFalse(self.check())

    def test_wrong_code(self):
        self.fault = (504, "SIMULATION_UNAVAILABLE")
        self.assertFalse(self.check())

    def test_missing_history(self):
        self.total = 1
        self.assertFalse(self.check())

    def test_wrong_history(self):
        self.codes[0] = "SUCCESS"
        self.assertFalse(self.check())

    def test_restart_on_history_error(self):
        self.error = RuntimeError("history unavailable")
        with self.assertRaisesRegex(RuntimeError, "history unavailable"):
            self.check()
        self.assertEqual(self.commands, ["stop", "start"])

    def test_lost_recovery_rows(self):
        self.after = 6
        self.assertFalse(self.check())

    def test_restart_on_interrupt(self):
        self.error = KeyboardInterrupt()
        with self.assertRaises(KeyboardInterrupt):
            self.check()
        self.assertEqual(self.commands, ["stop", "start"])
