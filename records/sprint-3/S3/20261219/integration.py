"""Run from repo root with PYTHONPATH=. and a JDK 25."""
import json
from pathlib import Path
import platform
import subprocess
import tempfile
import threading
from importlib.metadata import version

from waitress import create_server
from app.deliverable.productservices.simulation.service import app
from app.deliverable.productservices.simulation.three_reference import SAMPLES, request_for, reference

REV = "f27e74b8b32a7739baae08e5fc74232b1ed108ca"
SOURCE = "app/deliverable/core/src/application/src/main/java/com/sconnect/server/service/simulation/SimulationClient.java"
PROBE = "records/sprint-2/S2/20261218-retest/FactorProbe.java"
print(REV, platform.python_version(), version("pandapower"), version("waitress"))
subprocess.run(["javac", "-version"], check=True)
cases = dict(SAMPLES, invalid_p=(-1, 0, 1, .3), invalid_q=(1, .3, 1, .61),
             invalid_type=(True, .3, 1, .3), invalid_null=(1, None, 1, .3),
             invalid_string=(1, .3, "1", .3), retry=SAMPLES["default"])
requests = [json.dumps(request_for(*values)) for values in cases.values()]
with tempfile.TemporaryDirectory() as tmp:
    src = Path(tmp, "SimulationClient.java")
    src.write_bytes(subprocess.check_output(["git", "show", REV + ":" + SOURCE]))
    subprocess.run(["javac", "-d", tmp, str(src), PROBE], check=True)
    server = create_server(app, host="127.0.0.1", port=0, threads=2)
    threading.Thread(target=server.run, daemon=True).start()
    url = f"http://127.0.0.1:{server.effective_port}/simulate"
    try:
        output = subprocess.check_output(["java", "-cp", tmp, "FactorProbe", url, *requests],
                                         text=True, timeout=70)
    finally:
        server.close()
print(output)
rows = [line for line in output.splitlines() if line.strip()]
for (name, args), payload, row in zip(cases.items(), requests, rows, strict=True):
    print(name, payload)
    status, raw = row.split(" ", 1)
    data = json.loads(raw)
    if name.startswith("invalid_"):
        assert status == "400" and data["error"]["code"] == "INVALID_INPUT"
        continue
    assert status == "200" and data["converged"] is True
    assert data["caseId"] == "three-bus-20kv-v1"
    assert set(data) == {"caseId", "converged", "buses", "lines"}
    expected = reference(*args)
    for group, key, tol in [("buses", "voltagePu", 1e-8), ("lines", "loadingPercent", 1e-5)]:
        for item in data[group]:
            target = expected.pop(item["id"])
            error = abs(item[key] - target)
            print(item["id"], key, target, error, tol)
            assert error <= tol
    assert not expected
print("PASS", len(rows))
