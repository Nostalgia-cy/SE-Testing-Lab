"""Verify stable DESC ordering for four real PostgreSQL rows sharing createdAt."""
import json
import math
import os
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

BASE = os.environ["CORE_URL"].rstrip("/")
ACCOUNTS = json.loads(Path(os.environ["ACCOUNTS_FILE"]).read_text())
ACCOUNT = ACCOUNTS["engineer_a2"]


def request(method, path, body=None, token=None):
    headers = {"Accept": "application/json", "Content-Type": "application/json"}
    if token:
        headers["X-Authorization"] = "Bearer " + token
    payload = None if body is None else json.dumps(body).encode()
    try:
        with urlopen(Request(BASE + path, data=payload, headers=headers, method=method), timeout=20) as response:
            return response.status, json.loads(response.read())
    except HTTPError as error:
        return error.code, json.loads(error.read())


status, login = request("POST", "/api/auth/login", {"username": ACCOUNT["email"], "password": ACCOUNT["password"]})
assert status == 200, status
token = login["token"]
expected = [f"00000000-0000-0000-0000-00000000a00{i}" for i in (4, 3, 2, 1)]
for size in (1, 2, 3, 20, 100):
    pages = math.ceil(len(expected) / size)
    actual = []
    for page in range(pages + 1):
        status, body = request("GET", f"/api/simulation/history?page={page}&pageSize={size}", token=token)
        assert status == 200, status
        assert body["totalElements"] == 4 and body["totalPages"] == pages, body
        assert body["hasNext"] == (page + 1 < pages), body
        assert all(item["createdAt"] == "2026-12-17T08:00:00.456Z" for item in body["data"]), body
        actual.extend(item["runId"] for item in body["data"])
    assert actual == expected, (size, actual)
    print(f"PASS pageSize={size}: identical timestamps stably ordered by runId DESC across {pages} page(s)")

status, success = request("GET", "/api/simulation/history/" + expected[0], token=token)
assert status == 200 and success["status"] == "SUCCESS" and success["result"]["runId"] == expected[0]
status, failed = request("GET", "/api/simulation/history/" + expected[1], token=token)
assert status == 200 and failed["status"] == "SIMULATION_TIMEOUT" and failed["errorCode"] == "SIMULATION_TIMEOUT" and "result" not in failed
print("PASS success and failed rows with identical timestamps deserialize with their stored outcome")

status, login_a1 = request("POST", "/api/auth/login", {
    "username": ACCOUNTS["engineer_a1"]["email"], "password": ACCOUNTS["engineer_a1"]["password"],
})
assert status == 200, status
status, a1_list = request("GET", "/api/simulation/history?page=0&pageSize=100", token=login_a1["token"])
assert status == 200 and a1_list["totalElements"] == 8, a1_list
a1_ids = {item["runId"] for item in a1_list["data"]}
assert a1_ids.isdisjoint(expected), "A1 must not see A2's controlled rows"
status, hidden = request("GET", "/api/simulation/history/" + expected[0], token=login_a1["token"])
assert status == 404 and hidden["error"]["code"] == "HISTORY_NOT_FOUND", (status, hidden)
print("PASS reverse isolation: A1 still sees only own 8 rows and cannot read A2's controlled detail")
