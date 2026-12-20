import unittest

from app.deliverable.productservices.simulation.service import app
from app.deliverable.productservices.simulation.three_reference import SAMPLES, reference, request_for


class ThreeTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_sweep(self):
        for name, values in SAMPLES.items():
            with self.subTest(name=name):
                data = request_for(*values)
                data["loads"].reverse()
                r = self.client.post("/simulate", json=data)
                self.assertEqual(r.status_code, 200)
                result = r.json
                self.assertEqual(set(result), {"caseId", "converged", "buses", "lines"})
                self.assertEqual(result["caseId"], data["caseId"])
                self.assertIs(result["converged"], True)
                expected = reference(*values)
                for group, key, tol in [("buses", "voltagePu", 1e-8),
                                        ("lines", "loadingPercent", 1e-5)]:
                    for row in result[group]:
                        self.assertAlmostEqual(row[key], expected.pop(row["id"]), delta=tol)
                self.assertFalse(expected)

    def test_invalid(self):
        data = request_for(*SAMPLES["default"])
        a, b = data["loads"]
        for loads in [None, {}, [], [a], [a, a], [a, b, a], [None, a],
                      [a, dict(b, busId="BUS-C")], [a, dict(b, extra=1)],
                      [a, {"busId": "BUS-B", "pMw": 1}]]:
            self.reject(dict(data, loads=loads))
        for key, high in [("pMw", 2.01), ("qMvar", .61)]:
            for bad in [high, -.01, True, "0", None, [], float("inf"), float("nan")]:
                self.reject(dict(data, loads=[dict(a, **{key: bad}), b]))
        self.reject(dict(data, loadFactor=1))
        self.reject(dict(data, caseId="two-bus-20kv-v1"))
        self.reject({"caseId": data["caseId"]})

    def reject(self, data):
        r = self.client.post("/simulate", json=data)
        self.assertEqual(r.status_code, 400, data)
        self.assertEqual(r.json["error"]["code"], "INVALID_INPUT")

    def test_duplicate_keys_and_tail(self):
        import json
        raw = json.dumps(request_for(*SAMPLES["default"]))
        for bad in [raw + "{}", raw.replace('"pMw": 1', '"pMw": 2, "pMw": 1')]:
            response = self.client.post("/simulate", data=bad, content_type="application/json")
            self.assertEqual(response.status_code, 400)
            self.assertEqual(response.json["error"]["code"], "INVALID_INPUT")

    def test_tail_off_matches_original(self):
        old = self.client.post("/simulate", json={"caseId": "two-bus-20kv-v1"}).json
        data = request_for(*SAMPLES["tail_off"])
        new = self.client.post("/simulate", json=data).json
        def values(result, group, field):
            return {row["id"]: row[field] for row in result[group]}

        buses = values(new, "buses", "voltagePu")
        lines = values(new, "lines", "loadingPercent")
        self.assertAlmostEqual(buses["BUS-A"], buses["BUS-B"], delta=1e-8)
        self.assertAlmostEqual(buses["BUS-A"], values(old, "buses", "voltagePu")["BUS-LOAD"], delta=1e-8)
        self.assertAlmostEqual(lines["LINE-2"], 0, delta=1e-5)
        self.assertAlmostEqual(lines["LINE-1"], values(old, "lines", "loadingPercent")["LINE-1"], delta=1e-5)
