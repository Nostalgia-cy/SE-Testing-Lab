import math
import unittest
from concurrent.futures import ThreadPoolExecutor

from app.deliverable.productservices.simulation import case, service
from app.deliverable.productservices.simulation.reference import (
    LOADING_TOLERANCE_PP,
    VOLTAGE_TOLERANCE_PU,
    reference_values,
)


def request_factor(factor):
    with service.app.test_client() as client:
        return client.post("/simulate", json={"caseId": case.CASE_ID, "loadFactor": factor})


class FactorTests(unittest.TestCase):
    def check_factor(self, factor, response):
        self.assertEqual(response.status_code, 200)
        body = response.get_json()
        self.assertIs(body["converged"], True)
        expected = reference_values(factor)
        self.assertEqual(len(body["buses"]), 2)
        self.assertEqual(len(body["lines"]), 1)
        for bus in body["buses"]:
            self.assertAlmostEqual(bus["voltagePu"], expected["buses"][bus["id"]],
                                   delta=VOLTAGE_TOLERANCE_PU)
        line = body["lines"][0]
        self.assertAlmostEqual(line["loadingPercent"], expected["lines"][line["id"]],
                               delta=LOADING_TOLERANCE_PP)

    def test_boundaries_and_repeated_requests(self):
        for factor in (0.5, 1.5, 0.75, 1, 1.25, 0.5):
            with self.subTest(factor=factor):
                self.check_factor(factor, request_factor(factor))

    def test_default_is_one(self):
        response = request_factor(1.0)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json(), case.solve_case())

    def test_invalid_factors(self):
        for factor in (0.49999, 1.50001, True, False, None, "1", [], {}, 10**400,
                       math.nan, math.inf, -math.inf):
            with self.subTest(factor=factor):
                response = request_factor(factor)
                self.assertEqual(response.status_code, 400)
                self.assertEqual(response.get_json()["error"]["code"], "INVALID_INPUT")

    def test_concurrent_requests(self):
        factors = [0.5, 1.5, 1.0, 1.25] * 2
        with ThreadPoolExecutor(max_workers=4) as workers:
            for factor, response in zip(factors, workers.map(request_factor, factors)):
                self.check_factor(factor, response)
