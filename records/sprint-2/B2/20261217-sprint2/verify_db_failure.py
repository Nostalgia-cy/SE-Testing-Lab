"""With a temporary DB trigger installed, verify a real storage failure is a safe 500 and stores no row."""
import json
import os
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

BASE = os.environ["CORE_URL"].rstrip("/")
ACCOUNT = json.loads(Path(os.environ["ACCOUNTS_FILE"]).read_text())["engineer_a1"]
EVIDENCE = Path(__file__).with_name("database-failure-response.json")


def request(method, path, body=None, token=None):
    headers = {"Accept": "application/json", "Content-Type": "application/json"}
    if token:
        headers["X-Authorization"] = "Bearer " + token
    payload = None if body is None else json.dumps(body).encode()
    try:
        with urlopen(Request(BASE + path, data=payload, headers=headers, method=method), timeout=20) as response:
            return response.status, response.read().decode()
    except HTTPError as error:
        return error.code, error.read().decode()


status, raw = request("POST", "/api/auth/login", {
    "username": ACCOUNT["email"], "password": ACCOUNT["password"],
})
assert status == 200, status
token = json.loads(raw)["token"]
status, raw = request("GET", "/api/simulation/history?page=0&pageSize=100", token=token)
assert status == 200, status
before = json.loads(raw)
assert before["totalElements"] == 8

status, raw = request("POST", "/api/simulation/run", {"caseId": "two-bus-20kv-v1", "loadFactor": 1.23456789}, token=token)
assert status == 500, (status, raw[:300])
body = json.loads(raw)
EVIDENCE.write_text(json.dumps({"httpStatus": status, "body": body}, ensure_ascii=False, indent=2) + "\n")
assert body.get("message") == "Simulation history storage failed", body
assert body.get("errorCode") == 2, body
for marker in ("b2_internal_sentinel", "simulation_history", "secret-host", "PSQLException", "http://", "org.postgresql"):
    assert marker.lower() not in raw.lower(), (marker, raw)
print("PASS real DB write failure returned safe HTTP 500 GENERAL with fixed message; no constraint/driver detail leaked")

status, raw = request("GET", "/api/simulation/history?page=0&pageSize=100", token=token)
assert status == 200
after = json.loads(raw)
assert after["totalElements"] == 8 and all(item["loadFactor"] != 1.23456789 for item in after["data"])
print("PASS failed history write rolled back: A1 count remains 8 and no computed success was returned or stored")
