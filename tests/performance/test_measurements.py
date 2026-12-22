import json
import unittest
from pathlib import Path

import run_perf


class PerformanceResponseTests(unittest.TestCase):
    def test_measurements(self):
        source = Path(__file__).resolve().parents[2] / (
            "records/sprint-3/E3/20261222-docker/evidence/dual-model-upgrade.json"
        )
        runs = json.loads(source.read_text(encoding="utf-8"))
        for key in ("twoBusRun", "threeBusDefaultRun"):
            data = runs[key]

            def accepted():
                return run_perf.validate_sim_response(
                    200, json.dumps(data), 1.25, data["caseId"]
                )[0]

            self.assertTrue(accepted())
            for group, field in (("buses", "voltagePu"), ("lines", "loadingPercent")):
                row = data[group][0]
                original = row[field]
                for bad in ("NaN", str(original), True, None, float("nan"), float("inf")):
                    with self.subTest(model=key, field=field, bad=bad):
                        row[field] = bad
                        self.assertFalse(accepted())
                row[field] = original
