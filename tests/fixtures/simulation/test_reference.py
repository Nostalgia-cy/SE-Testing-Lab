import copy
import unittest

from check_reference import check, reference


class ReferenceCheckTests(unittest.TestCase):
    def setUp(self):
        values = reference()
        self.result = {'caseId': 'two-bus-20kv-v1', 'converged': True,
                       'buses': [{'id': 'BUS-SLACK', 'voltagePu': 1.0},
                                 {'id': 'BUS-LOAD', 'voltagePu': values['voltagePu']}],
                       'lines': [{'id': 'LINE-1', 'loadingPercent': values['loadingPercent']}]}

    def test_voltage_and_current_match_published_analytic_reference(self):
        values = reference()
        self.assertAlmostEqual(values['voltagePu'], 0.9991989968543008, delta=1e-12)
        self.assertAlmostEqual(values['loadingPercent'], 30.162729307766934, delta=1e-10)
        check(self.result)

    def test_rejects_unit_scaling_nonfinite_boolean_and_out_of_tolerance(self):
        for value in [0.301627293, float('nan'), float('inf'), True, 30.17]:
            with self.subTest(value=value), self.assertRaises(AssertionError):
                result = copy.deepcopy(self.result)
                result['lines'][0]['loadingPercent'] = value
                check(result)

    def test_rejects_missing_duplicate_and_nonconverged_results(self):
        for mutate in [lambda r: r['buses'].pop(),
                       lambda r: r['buses'][1].update(id='BUS-SLACK'),
                       lambda r: r.update(converged=False),
                       lambda r: r.update(caseId='unknown')]:
            with self.subTest(mutate=mutate), self.assertRaises(AssertionError):
                result = copy.deepcopy(self.result)
                mutate(result)
                check(result)
