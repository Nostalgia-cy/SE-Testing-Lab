"""Real loopback stop/restart check for Issue #30. The service endpoint remains G0-compliant."""
import json
import os
import subprocess
import time
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

BASE = os.environ["CORE_URL"].rstrip("/")
S1_PORT = int(os.environ.get("S1_PORT", "18080"))
S1_VENV = Path(os.environ["S1_VENV"])
S1_ROOT = Path(os.environ["S1_REPO_ROOT"])
ACCOUNT = json.loads(Path(os.environ["ACCOUNTS_FILE"]).read_text())["engineer_a1"]


def request(method, path, body=None, token=None):
    headers = {"Accept": "application/json", "Content-Type": "application/json"}
    if token:
        headers["X-Authorization"] = "Bearer " + token
    payload = None if body is None else json.dumps(body).encode()
    started = time.monotonic_ns()
    try:
        with urlopen(Request(BASE + path, data=payload, headers=headers, method=method), timeout=20) as response:
            raw = response.read().decode()
            status = response.status
    except HTTPError as error:
        raw = error.read().decode()
        status = error.code
    return status, json.loads(raw) if raw else None, (time.monotonic_ns() - started) / 1_000_000


def start_s1():
    env = os.environ.copy()
    env.update({"PYTHONPATH": str(S1_ROOT), "OPENBLAS_NUM_THREADS": "1"})
    process = subprocess.Popen([
        str(S1_VENV / "waitress-serve"), f"--listen=127.0.0.1:{S1_PORT}", "--threads=4",
        "app.deliverable.productservices.simulation.service:app",
    ], cwd=S1_ROOT, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    deadline = time.monotonic() + 30
    while time.monotonic() < deadline:
        if process.poll() is not None:
            raise AssertionError("real S1 exited during startup")
        try:
            with urlopen(f"http://127.0.0.1:{S1_PORT}/health", timeout=2) as response:
                if response.status == 200:
                    return process
        except (HTTPError, URLError, TimeoutError):
            time.sleep(0.2)
    process.terminate()
    raise AssertionError("real S1 did not become ready")


def stop_s1(process):
    process.terminate()
    try:
        process.wait(timeout=10)
    except subprocess.TimeoutExpired:
        process.kill()
        process.wait(timeout=5)
    deadline = time.monotonic() + 10
    while time.monotonic() < deadline:
        try:
            urlopen(f"http://127.0.0.1:{S1_PORT}/health", timeout=1)
            time.sleep(0.1)
        except (HTTPError, URLError, TimeoutError):
            return
    raise AssertionError("real S1 did not stop")


status, login, _ = request("POST", "/api/auth/login", {"username": ACCOUNT["email"], "password": ACCOUNT["password"]})
assert status == 200, status
token = login["token"]
case = {"caseId": "two-bus-20kv-v1"}
s1 = start_s1()
try:
    status, body, elapsed = request("POST", "/api/simulation/run", case, token)
    assert status == 200, (status, body)
    print(f"PASS before stop: HTTP 200 converged={body['converged']} elapsed_ms={elapsed:.2f} runId={body['runId']}")

    stop_s1(s1)
    s1 = None
    for attempt in (1, 2):
        status, body, elapsed = request("POST", "/api/simulation/run", case, token)
        assert status == 503 and body == {"error": {"code": "SIMULATION_UNAVAILABLE", "message": "仿真服务不可用"}}, (status, body)
        assert elapsed < 1000, f"loopback connection refusal took {elapsed:.1f} ms"
        print(f"PASS loopback stopped service request {attempt}: HTTP 503 SIMULATION_UNAVAILABLE elapsed_ms={elapsed:.2f}")

    s1 = start_s1()
    status, body, elapsed = request("POST", "/api/simulation/run", case, token)
    assert status == 200, (status, body)
    print(f"PASS recovered service retry: HTTP 200 converged={body['converged']} elapsed_ms={elapsed:.2f} runId={body['runId']}")
finally:
    if s1 is not None:
        stop_s1(s1)

print("SUMMARY loopback closed port refuses immediately -> G0 503 SIMULATION_UNAVAILABLE, two attempts, then recovery succeeds")
