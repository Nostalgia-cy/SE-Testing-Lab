"""Independent physical-unit fixed-point check; no pandapower dependency.

Checks an exported result, not a live service. Uses phase volts, watts and ohms,
independent of S1-a's per-unit quadratic/Decimal implementation.
"""
import argparse
import cmath
import json
import math
from pathlib import Path


def reference():
    source = 20000 / math.sqrt(3)
    power = complex(1e6, 0.3e6) / 3
    impedance = complex(0.2, 0.4)
    voltage = complex(source)
    for _ in range(100):
        current = (power / voltage).conjugate()
        updated = source - impedance * current
        if abs(updated - voltage) < 1e-10:
            voltage = updated
            break
        voltage = updated
    else:
        raise AssertionError('Reference iteration did not converge')
    current = (power / voltage).conjugate()
    assert abs(source - voltage - impedance * current) < 1e-8
    assert abs(3 * voltage * current.conjugate() - 3 * power) < 1e-7
    return dict(voltagePu=abs(voltage) / source,
                loadingPercent=abs(current) / 100 * 100,
                angleDegrees=math.degrees(cmath.phase(voltage)))


def check(result):
    assert result['caseId'] == 'two-bus-20kv-v1'
    assert result['converged'] is True
    assert len(result['buses']) == 2 and len(result['lines']) == 1
    buses = {x['id']: x['voltagePu'] for x in result['buses']}
    lines = {x['id']: x['loadingPercent'] for x in result['lines']}
    assert set(buses) == {'BUS-SLACK', 'BUS-LOAD'}
    assert set(lines) == {'LINE-1'}
    ref = reference()
    differences = {}
    for name, actual, expected, tolerance in (
        ('BUS-SLACK', buses['BUS-SLACK'], 1.0, 1e-8),
        ('BUS-LOAD', buses['BUS-LOAD'], ref['voltagePu'], 1e-8),
        ('LINE-1', lines['LINE-1'], ref['loadingPercent'], 1e-5),
    ):
        assert type(actual) in (int, float) and math.isfinite(actual), name
        differences[name] = abs(actual - expected)
        assert differences[name] <= tolerance, (name, actual, expected)
    return {'reference': ref, 'absoluteDifferences': differences,
            'scope': 'exported-result verification; not live integration',
            'tolerances': 'candidate from PR #11; leader approval pending'}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('result', type=Path)
    args = parser.parse_args()
    print(json.dumps(check(json.loads(args.result.read_text())), indent=2))
