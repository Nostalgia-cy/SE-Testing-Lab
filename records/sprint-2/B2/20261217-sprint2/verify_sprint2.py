"""End-to-end Sprint 2 backend verification with real core, PostgreSQL and S1.

Credentials are read from ACCOUNTS_FILE and never printed. The script starts its
own real PR #18 pandapower service, stops it briefly to produce one accepted
SIMULATION_UNAVAILABLE history record, then restarts it for recovery checks.
"""
import hashlib
import json
import math
import os
import random
import subprocess
import time
import uuid
from datetime import datetime
from decimal import Decimal, localcontext
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


BASE = os.environ["CORE_URL"].rstrip("/")
ACCOUNTS = json.loads(Path(os.environ["ACCOUNTS_FILE"]).read_text())
EVIDENCE = Path(os.environ["EVIDENCE_JSON"])
S1_PORT = int(os.environ.get("S1_PORT", "18080"))
S1_VENV = Path(os.environ["S1_VENV"])
S1_ROOT = Path(os.environ["S1_REPO_ROOT"])
CASE = "two-bus-20kv-v1"
MISSING = object()
STEPS = []


def expect(label, actual, expected):
    if actual != expected:
        raise AssertionError(f"{label}: expected {expected!r}, received {actual!r}")
    STEPS.append(label)
    print(f"PASS {label}")


def http(method, path, body=MISSING, token=None, raw=None, content_type="application/json"):
    headers = {"Accept": "application/json"}
    if content_type:
        headers["Content-Type"] = content_type
    if token:
        headers["X-Authorization"] = "Bearer " + token
    if raw is not None:
        payload = raw
    elif body is MISSING:
        payload = None
    else:
        payload = json.dumps(body, ensure_ascii=False, allow_nan=False).encode()
    req = Request(BASE + path, data=payload, headers=headers, method=method)
    try:
        with urlopen(req, timeout=30) as response:
            data = response.read()
            status = response.status
    except HTTPError as error:
        data = error.read()
        status = error.code
    try:
        parsed = json.loads(data) if data else None
    except (UnicodeDecodeError, json.JSONDecodeError):
        parsed = None
    text = data.decode(errors="replace")
    return status, parsed, text


def code_of(body):
    if not isinstance(body, dict):
        return None
    if isinstance(body.get("error"), dict) and isinstance(body["error"].get("code"), str):
        return body["error"]["code"]
    if isinstance(body.get("code"), str):
        return body["code"]
    return {10: "AUTHENTICATION", 20: "PERMISSION_DENIED", 31: "BAD_REQUEST_PARAMS"}.get(body.get("errorCode"))


def assert_error(label, result, status, code=None, message=None):
    actual_status, body, text = result
    expect(label + " HTTP status", actual_status, status)
    if code is not None:
        expect(label + " error code", code_of(body), code)
    if message is not None:
        expect(label + " safe message", body.get("error", {}).get("message"), message)
    lowered = text.lower()
    for marker in ("http://", "https://", "127.0.0.1", "secret-token", "exception", "traceback"):
        if marker in lowered:
            raise AssertionError(f"{label}: response leaked {marker!r}")


def login(name):
    account = ACCOUNTS[name]
    status, body, _ = http("POST", "/api/auth/login", {
        "username": account["email"], "password": account["password"],
    })
    expect(name + " real password login", status, 200)
    if not body.get("token") or not body.get("refreshToken"):
        raise AssertionError(name + " login did not return a token pair")
    status, profile, _ = http("GET", "/api/auth/user", token=body["token"])
    expect(name + " authenticated profile", status, 200)
    expect(name + " token authority", profile.get("authority"), account["authority"])
    return account, body["token"], profile


def reference(load_factor):
    """Independent analytic solution on the documented 20 kV / 1 MVA base."""
    with localcontext() as ctx:
        ctx.prec = 40
        zbase = Decimal("20") ** 2 / Decimal("1")
        r = Decimal("0.2") / zbase
        x = Decimal("0.4") / zbase
        factor = Decimal(str(load_factor))
        p, q = factor * Decimal("1"), factor * Decimal("0.3")
        b = Decimal("1") - 2 * (r * p + x * q)
        c = (r ** 2 + x ** 2) * (p ** 2 + q ** 2)
        voltage = ((b + (b ** 2 - 4 * c).sqrt()) / 2).sqrt()
        current_base = Decimal("1") / (Decimal("3").sqrt() * Decimal("20"))
        current = (p ** 2 + q ** 2).sqrt() / voltage * current_base
        return Decimal("1"), voltage, current / Decimal("0.1") * Decimal("100")


def assert_json_finite(value):
    if isinstance(value, float):
        if not math.isfinite(value):
            raise AssertionError("non-finite numeric value")
    elif isinstance(value, list):
        for item in value:
            assert_json_finite(item)
    elif isinstance(value, dict):
        for item in value.values():
            assert_json_finite(item)


def approx(actual, expected, tolerance):
    if not isinstance(actual, (int, float)) or isinstance(actual, bool):
        raise AssertionError(f"expected finite number, received {actual!r}")
    delta = abs(float(actual) - float(expected))
    if delta > tolerance:
        raise AssertionError(f"numeric mismatch: actual={actual}, expected={expected}, abs_error={delta}, tolerance={tolerance}")
    return delta


def check_success(label, body, factor):
    assert_json_finite(body)
    expect(label + " public fields", set(body), {"runId", "caseId", "loadFactor", "converged", "buses", "lines"})
    expect(label + " case", body["caseId"], CASE)
    expect(label + " converged", body["converged"], True)
    expect(label + " effective factor", float(body["loadFactor"]), float(factor))
    run_id = str(uuid.UUID(body["runId"]))
    expect(label + " canonical UUID", run_id, body["runId"])
    buses = {row["id"]: row["voltagePu"] for row in body["buses"]}
    lines = {row["id"]: row["loadingPercent"] for row in body["lines"]}
    expect(label + " bus IDs", set(buses), {"BUS-SLACK", "BUS-LOAD"})
    expect(label + " line IDs", set(lines), {"LINE-1"})
    expected_slack, expected_load, expected_loading = reference(factor)
    slack_error = approx(buses["BUS-SLACK"], expected_slack, 1e-8)
    load_error = approx(buses["BUS-LOAD"], expected_load, 1e-8)
    loading_error = approx(lines["LINE-1"], expected_loading, 1e-5)
    print(f"PASS {label} independent analytic reference: factor={factor}, "
          f"BUS-LOAD={buses['BUS-LOAD']:.12f} pu (delta {load_error:.3g}), "
          f"LINE-1={lines['LINE-1']:.9f}% (delta {loading_error:.3g})")
    STEPS.append(label + " independent analytic reference")
    return {
        "runId": run_id, "caseId": body["caseId"], "loadFactor": body["loadFactor"],
        "converged": body["converged"], "buses": body["buses"], "lines": body["lines"],
        "analyticDelta": {"BUS-SLACK": slack_error, "BUS-LOAD": load_error, "LINE-1": loading_error},
    }


def iso_ms(text):
    if not isinstance(text, str) or not text.endswith("Z"):
        raise AssertionError(f"createdAt is not UTC ISO-8601: {text!r}")
    return int(round(datetime.fromisoformat(text.replace("Z", "+00:00")).timestamp() * 1000))


def list_history(token, page_size=100, page=0, extra=""):
    return http("GET", f"/api/simulation/history?page={page}&pageSize={page_size}{extra}", token=token)


def start_s1():
    env = os.environ.copy()
    env.update({"PYTHONPATH": str(S1_ROOT), "OPENBLAS_NUM_THREADS": "1"})
    process = subprocess.Popen([
        str(S1_VENV / "waitress-serve"), f"--listen=127.0.0.1:{S1_PORT}", "--threads=4",
        "app.deliverable.productservices.simulation.service:app",
    ], cwd=S1_ROOT, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    deadline = time.monotonic() + 45
    while time.monotonic() < deadline:
        if process.poll() is not None:
            raise AssertionError("real S1 service exited during startup")
        try:
            with urlopen(f"http://127.0.0.1:{S1_PORT}/health", timeout=2) as response:
                if response.status == 200 and json.loads(response.read()).get("status") == "ok":
                    return process
        except (HTTPError, URLError, TimeoutError):
            time.sleep(0.25)
    process.terminate()
    raise AssertionError("real S1 service did not become ready")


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
            time.sleep(0.2)
        except (HTTPError, URLError, TimeoutError):
            return
    raise AssertionError("real S1 service did not stop")


record = {"caseId": CASE, "successes": {}, "checks": STEPS}
accounts, tokens, profiles = {}, {}, {}
for role in ("sys_admin", "tenant_admin_a", "tenant_admin_b", "customer_a", "engineer_a1", "engineer_a2", "engineer_b1"):
    accounts[role], tokens[role], profiles[role] = login(role)

wrong = http("POST", "/api/auth/login", {"username": accounts["engineer_a1"]["email"], "password": "wrong-password-for-negative-check"})
assert_error("engineer wrong password rejected", wrong, 401)
a1_token = tokens["engineer_a1"]
parts = a1_token.split(".")
tampered = parts[0] + "." + ("A" if parts[1][0] != "A" else "B") + parts[1][1:] + "." + parts[2]
for label, token in (("anonymous", None), ("invalid token", "invalid"), ("tampered token", tampered)):
    assert_error(label + " run rejected", http("POST", "/api/simulation/run", {"caseId": CASE}, token=token), 401)
    assert_error(label + " history rejected", http("GET", "/api/simulation/history", token=token), 401)

for role in ("sys_admin", "tenant_admin_a", "tenant_admin_b", "customer_a"):
    assert_error(role + " run denied", http("POST", "/api/simulation/run", {"caseId": CASE}, token=tokens[role]), 403)
    assert_error(role + " list denied", http("GET", "/api/simulation/history", token=tokens[role]), 403)
    assert_error(role + " detail denied", http("GET", "/api/simulation/history/" + str(uuid.uuid4()), token=tokens[role]), 403)

status, body, _ = http("POST", "/api/user?sendActivationMail=false", {
    "email": "engineer-cannot-assign@b2.example.invalid", "authority": "SIMULATION_ENGINEER",
}, token=a1_token)
expect("engineer cannot assign engineer role", status, 403)

status, initial, _ = list_history(a1_token)
expect("fresh engineer history list", status, 200)
expect("fresh history shape", set(initial), {"data", "totalElements", "totalPages", "hasNext"})
expect("fresh history empty", (initial["totalElements"], initial["totalPages"], initial["hasNext"], initial["data"]), (0, 0, False, []))

invalid_requests = [
    ("below lower bound", {"caseId": CASE, "loadFactor": 0.49}, 400, "INVALID_INPUT"),
    ("above upper bound", {"caseId": CASE, "loadFactor": 1.51}, 400, "INVALID_INPUT"),
    ("boolean factor", {"caseId": CASE, "loadFactor": True}, 400, "INVALID_INPUT"),
    ("string factor", {"caseId": CASE, "loadFactor": "1.0"}, 400, "INVALID_INPUT"),
    ("null factor", {"caseId": CASE, "loadFactor": None}, 400, "INVALID_INPUT"),
    ("array factor", {"caseId": CASE, "loadFactor": []}, 400, "INVALID_INPUT"),
    ("object factor", {"caseId": CASE, "loadFactor": {}}, 400, "INVALID_INPUT"),
    ("forged tenantId", {"caseId": CASE, "tenantId": accounts["engineer_b1"]["tenant_id"]}, 400, "INVALID_INPUT"),
    ("forged userId", {"caseId": CASE, "userId": accounts["engineer_a2"]["user_id"]}, 400, "INVALID_INPUT"),
    ("forged runId", {"caseId": CASE, "runId": str(uuid.uuid4())}, 400, "INVALID_INPUT"),
    ("forged endpoint", {"caseId": CASE, "endpoint": "http://127.0.0.1:18080/simulate"}, 400, "INVALID_INPUT"),
    ("missing case", {"loadFactor": 1.0}, 400, "INVALID_INPUT"),
    ("blank case", {"caseId": "   "}, 400, "INVALID_INPUT"),
    ("unknown case rejected before history", {"caseId": "unknown-case"}, 404, "UNKNOWN_CASE"),
]
for label, payload, status, code in invalid_requests:
    assert_error(label, http("POST", "/api/simulation/run", payload, token=a1_token), status, code, "输入参数错误" if status == 400 else "算例不存在")
raw_invalid = [
    ("empty body", b""), ("malformed JSON", b"{"), ("duplicate loadFactor", b'{"caseId":"two-bus-20kv-v1","loadFactor":1.0,"loadFactor":1.5}'),
    ("NaN literal", b'{"caseId":"two-bus-20kv-v1","loadFactor":NaN}'),
    ("overflow literal", b'{"caseId":"two-bus-20kv-v1","loadFactor":1e400}'),
    ("trailing JSON", b'{"caseId":"two-bus-20kv-v1"} {}'),
]
for label, raw in raw_invalid:
    assert_error(label, http("POST", "/api/simulation/run", raw=raw, token=a1_token), 400, "INVALID_INPUT", "输入参数错误")
assert_error("non-JSON media type", http("POST", "/api/simulation/run", raw=b'{"caseId":"two-bus-20kv-v1"}', token=a1_token, content_type="text/plain"), 415, "UNSUPPORTED_MEDIA_TYPE", "请求格式错误")
oversize = b'{"caseId":"two-bus-20kv-v1","padding":"' + b"x" * 4100 + b'"}'
assert_error("oversize request rejected", http("POST", "/api/simulation/run", raw=oversize, token=a1_token), 413, "PAYLOAD_TOO_LARGE", "请求体过大")
status, after_rejections, _ = list_history(a1_token)
expect("all rejected requests leave history empty", (status, after_rejections["totalElements"]), (200, 0))

s1 = start_s1()
try:
    a1_runs = []
    # Omitted field exercises the S1/core default. Explicit numeric values include both closed bounds.
    for label, payload, expected_factor in (
        ("default", {"caseId": CASE}, 1.0),
        ("lower bound", {"caseId": CASE, "loadFactor": 0.5}, 0.5),
        ("intermediate", {"caseId": CASE, "loadFactor": 0.75}, 0.75),
        ("explicit integer", {"caseId": CASE, "loadFactor": 1}, 1.0),
        ("intermediate high", {"caseId": CASE, "loadFactor": 1.25}, 1.25),
        ("upper bound", {"caseId": CASE, "loadFactor": 1.5}, 1.5),
    ):
        started = int(time.time() * 1000)
        status, response, text = http("POST", "/api/simulation/run", payload, token=a1_token)
        finished = int(time.time() * 1000)
        expect("engineer A1 " + label + " HTTP 200", status, 200)
        safe = check_success("engineer A1 " + label, response, expected_factor)
        safe.update({"requestStartedMs": started, "requestFinishedMs": finished})
        record["successes"][safe["runId"]] = safe
        a1_runs.append(safe)

    rising = sorted(a1_runs, key=lambda item: item["loadFactor"])
    voltage = {round(float(item["loadFactor"]), 12): next(row["voltagePu"] for row in item["buses"] if row["id"] == "BUS-LOAD") for item in rising}
    loading = {round(float(item["loadFactor"]), 12): item["lines"][0]["loadingPercent"] for item in rising}
    ordered_factors = sorted(voltage)
    if not all(voltage[a] > voltage[b] for a, b in zip(ordered_factors, ordered_factors[1:])):
        raise AssertionError("load voltage did not decrease monotonically as load factor rose")
    if not all(loading[a] < loading[b] for a, b in zip(ordered_factors, ordered_factors[1:])):
        raise AssertionError("line loading did not increase monotonically as load factor rose")
    print("PASS real pandapower voltage decreases and line loading increases across 0.5..1.5")
    STEPS.append("monotonic scaling")

    t_b = int(time.time() * 1000)
    status, b_response, _ = http("POST", "/api/simulation/run", {"caseId": CASE, "loadFactor": 0.8}, token=tokens["engineer_b1"])
    expect("engineer B1 real run", status, 200)
    b_run = check_success("engineer B1", b_response, 0.8)
    if not (t_b - 5 <= int(time.time() * 1000)):
        raise AssertionError("invalid request clock")
    record["tenantB"] = b_run

    status, a2_initial, _ = list_history(tokens["engineer_a2"])
    expect("same-tenant engineer A2 cannot see A1 history", (status, a2_initial["totalElements"]), (200, 0))
    status, b_list, _ = list_history(tokens["engineer_b1"])
    expect("tenant B engineer sees exactly own run", (status, b_list["totalElements"], [x["runId"] for x in b_list["data"]]), (200, 1, [b_run["runId"]]))
    status, a1_list, _ = list_history(a1_token)
    expect("tenant A engineer A1 sees only own accepted runs", (status, a1_list["totalElements"]), (200, len(a1_runs)))
    expect("tenant A list excludes tenant B", b_run["runId"] not in {x["runId"] for x in a1_list["data"]}, True)

    forged_query = f"&tenantId={accounts['engineer_b1']['tenant_id']}&userId={accounts['engineer_b1']['user_id']}&runId={b_run['runId']}"
    status, forged_list, _ = list_history(a1_token, extra=forged_query)
    expect("forged owner query params ignored", status, 200)
    expect("forged query cannot add B history", [x["runId"] for x in forged_list["data"]], [x["runId"] for x in a1_list["data"]])

    invisible_error = None
    for actor in ("engineer_a2", "engineer_b1"):
        error = http("GET", "/api/simulation/history/" + a1_runs[0]["runId"], token=tokens[actor])
        assert_error(actor + " cannot read A1 detail", error, 404, "HISTORY_NOT_FOUND", "历史记录不存在")
        invisible_error = error
    missing = http("GET", "/api/simulation/history/" + str(uuid.uuid4()), token=a1_token)
    assert_error("owner nonexistent detail", missing, 404, "HISTORY_NOT_FOUND", "历史记录不存在")
    expect("invisible and nonexistent detail bodies indistinguishable", invisible_error[1:], missing[1:])
    assert_error("tenant A cannot read B detail", http("GET", "/api/simulation/history/" + b_run["runId"], token=a1_token), 404, "HISTORY_NOT_FOUND", "历史记录不存在")
    assert_error("invalid history id", http("GET", "/api/simulation/history/not-a-uuid", token=a1_token), 400, "INVALID_INPUT", "输入参数错误")

    expected_keys = {"runId", "caseId", "loadFactor", "createdAt", "status"}
    for run in a1_runs:
        status, detail, _ = http("GET", "/api/simulation/history/" + run["runId"], token=a1_token)
        expect("owner detail " + run["runId"], status, 200)
        expect("success detail has stored result and no error", set(detail), expected_keys | {"result"})
        expect("detail run maps to request", (detail["runId"], detail["caseId"], detail["status"], detail["errorCode"] if "errorCode" in detail else None), (run["runId"], CASE, "SUCCESS", None))
        expect("detail factor matches input", float(detail["loadFactor"]), float(run["loadFactor"]))
        expect("detail result exactly equals run response", detail["result"], {key: run[key] for key in ("runId", "caseId", "loadFactor", "converged", "buses", "lines")})
        created_ms = iso_ms(detail["createdAt"])
        if not run["requestStartedMs"] - 5 <= created_ms <= run["requestFinishedMs"] + 5:
            raise AssertionError("createdAt outside actual request interval")
        run["createdAt"] = detail["createdAt"]
        run["createdAtMs"] = created_ms
    print("PASS stored input, UTC time, status and result correspond to each real run")
    STEPS.append("stored fields correspond to runs")

    status, first, _ = http("GET", "/api/simulation/history", token=a1_token)
    expect("default page=0 pageSize=20", (status, first["totalElements"], first["totalPages"], first["hasNext"]), (200, len(a1_runs), 1, False))
    expect("list items omit result", all(set(item) == expected_keys for item in first["data"]), True)
    expected_order = [item["runId"] for item in sorted(a1_runs, key=lambda item: (item["createdAtMs"], item["runId"]), reverse=True)]
    for size in (1, 2, 3, 100):
        collected = []
        page_count = math.ceil(len(a1_runs) / size)
        for page in range(page_count + 1):
            status, paged, _ = list_history(a1_token, page_size=size, page=page)
            expect(f"pagination size={size} page={page} status", status, 200)
            expect(f"pagination size={size} page={page} totals", (paged["totalElements"], paged["totalPages"]), (len(a1_runs), page_count))
            expect(f"pagination size={size} page={page} hasNext", paged["hasNext"], page + 1 < page_count)
            if page == page_count:
                expect(f"pagination size={size} beyond last is empty", paged["data"], [])
            collected.extend(item["runId"] for item in paged["data"])
        expect(f"pagination size={size} stable full order", collected, expected_order)

    for page, size in ((-1, 20), (0, 0), (0, 101), (-1, 101)):
        assert_error(f"invalid pagination page={page} pageSize={size}", list_history(a1_token, page_size=size, page=page), 400, "INVALID_INPUT", "输入参数错误")

    stop_s1(s1)
    failure_started = int(time.time() * 1000)
    status, failed, text = http("POST", "/api/simulation/run", {"caseId": CASE, "loadFactor": 1.2}, token=a1_token)
    failure_finished = int(time.time() * 1000)
    assert_error("real S1 outage maps safely", (status, failed, text), 503, "SIMULATION_UNAVAILABLE", "仿真服务不可用")
    s1 = start_s1()
    status, recovered, _ = http("POST", "/api/simulation/run", {"caseId": CASE, "loadFactor": 1.1}, token=a1_token)
    expect("real S1 restored and next run succeeds", status, 200)
    recovery = check_success("engineer A1 recovery", recovered, 1.1)
    record["successes"][recovery["runId"]] = recovery

    status, final_list, _ = list_history(a1_token)
    expect("failure and recovery both stored", (status, final_list["totalElements"]), (200, len(a1_runs) + 2))
    failed_items = [item for item in final_list["data"] if item["status"] == "SIMULATION_UNAVAILABLE"]
    expect("one failed history item", len(failed_items), 1)
    failed_item = failed_items[0]
    expect("failed item code and factor", (failed_item["caseId"], float(failed_item["loadFactor"]), failed_item["errorCode"]), (CASE, 1.2, "SIMULATION_UNAVAILABLE"))
    failed_ms = iso_ms(failed_item["createdAt"])
    if not failure_started - 5 <= failed_ms <= failure_finished + 5:
        raise AssertionError("failed record timestamp outside actual outage request")
    status, failed_detail, _ = http("GET", "/api/simulation/history/" + failed_item["runId"], token=a1_token)
    expect("failed detail HTTP 200", status, 200)
    expect("failed detail has safe summary and no fake result", set(failed_detail), expected_keys | {"errorCode"})
    expect("failed detail state", (failed_detail["status"], failed_detail["errorCode"]), ("SIMULATION_UNAVAILABLE", "SIMULATION_UNAVAILABLE"))
    expect("failure has no result", "result" in failed_detail, False)
    record["failure"] = failed_detail
    record["recoveryRunId"] = recovery["runId"]
    record["finalA1Total"] = final_list["totalElements"]
finally:
    if s1 is not None:
        stop_s1(s1)

record["checks"] = STEPS
EVIDENCE.write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n")
digest = hashlib.sha256(EVIDENCE.read_bytes()).hexdigest()
print(f"PASS real HTTP verification completed: {len(STEPS)} checks; evidence SHA-256 {digest}")
