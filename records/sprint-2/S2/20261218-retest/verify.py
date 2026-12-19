"""Run the actual PR #27 Java client against the running simulation container."""
import json
import subprocess
import sys

from app.deliverable.productservices.simulation.reference import (
    LOADING_TOLERANCE_PP, VOLTAGE_TOLERANCE_PU, reference_values,
)

factors = [None, 0.5, 1.5, 1.0, 0.75, 1.25, 0.5, 0.49, 1.51, True, "1"]
requests = []
for factor in factors:
    payload = {"caseId": "two-bus-20kv-v1"}
    if factor is not None:
        payload["loadFactor"] = factor
    requests.append(json.dumps(payload))

run = subprocess.run(
    ["java", "-cp", ".tmp/probe18", "FactorProbe", sys.argv[1] + "/simulate", *requests],
    check=True, capture_output=True, text=True, timeout=70,
)
for factor, line in zip(factors, [s for s in run.stdout.splitlines() if s.strip()], strict=True):
    status, raw = line.split(" ", 1)
    body = json.loads(raw)
    print(json.dumps(factor), line)
    if factor is not None and (type(factor) is not float or not 0.5 <= factor <= 1.5):
        assert status == "400" and body["error"]["code"] == "INVALID_INPUT"
        continue
    assert status == "200" and body["converged"] is True
    assert body["caseId"] == "two-bus-20kv-v1"
    if factor is None: default = body
    if factor == 1.0: assert body == default
    expected = reference_values(1 if factor is None else factor)
    for key, field, tolerance in [
        ("buses", "voltagePu", VOLTAGE_TOLERANCE_PU),
        ("lines", "loadingPercent", LOADING_TOLERANCE_PP),
    ]:
        assert sorted(item["id"] for item in body[key]) == sorted(expected[key])
        for item in body[key]:
            assert abs(item[field] - expected[key][item["id"]]) <= tolerance

