"""Run against the disposable U2 Docker environment. Output contains no credentials."""
import json
import os
import uuid
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

base = os.environ["CORE_URL"]
accounts = json.loads(Path(os.environ["ACCOUNTS_FILE"]).read_text())
output = Path(os.environ["U2_EVIDENCE"])
case = "two-bus-20kv-v1"
history_path = "/api/simulation/history"
run_path = "/api/simulation/run"

def request(path, token=None, body=None):
    headers = {"Content-Type": "application/json"}
    if token:
        headers["X-Authorization"] = "Bearer " + token
    req = Request(base + path, None if body is None else json.dumps(body).encode(), headers)
    try:
        with urlopen(req, timeout=20) as reply:
            return reply.status, json.load(reply)
    except HTTPError as error:
        return error.code, json.load(error)

def login(account):
    status, data = request("/api/auth/login", body={"username": account["email"], "password": account["password"]})
    assert status == 200
    token = data["token"]
    status, profile = request("/api/auth/user", token)
    assert status == 200 and profile["authority"] == account["authority"]
    return token

def page(token, index=0, size=20):
    status, data = request(f"{history_path}?page={index}&pageSize={size}", token)
    assert status == 200
    return data

def detail(token, run_id):
    return request(f"{history_path}/{run_id}", token)

def run(token, **body):
    return request(run_path, token, {"caseId": case, **body})

tokens = {name: login(account) for name, account in accounts.items()}
a1, a2, b1 = (tokens[name] for name in ("engineer_a1", "engineer_a2", "engineer_b1"))
start = page(a1)["totalElements"]
assert page(a2) == {"data": [], "totalElements": 0, "totalPages": 0, "hasNext": False}
assert page(b1)["totalElements"] == 0
assert request(history_path)[0] == 401
for name in ("sys_admin", "tenant_admin_a", "tenant_admin_b", "customer_a"):
    token = tokens[name]
    assert request(history_path, token)[0] == 403
    assert detail(token, str(uuid.uuid4()))[0] == 403
    assert run(token)[0] == 403
assert request(f"{history_path}?page=-1", a1)[0] == 400
assert request(f"{history_path}?pageSize=101", a1)[0] == 400
assert request(f"{history_path}?page=abc", a1)[0] == 400
assert detail(a1, "bad-id")[0] == 400
print("PASS U2-07/U2-11/U2-12 real empty state, login, roles, and paging validation")

references = {
    0.5: (0.9995997494508316, 15.075318337797864),
    1.0: (0.9991989968543008, 30.16272930776694),
    1.25: (0.9989984318420351, 37.71098120136258),
    1.5: (0.9987977407815526, 45.262270281756926),
}
successes = []
for supplied in (None, 1.0, 0.5, 1.25, 1.5):
    factor = 1.0 if supplied is None else supplied
    status, result = run(a1, **({} if supplied is None else {"loadFactor": supplied}))
    assert status == 200 and result["converged"] and result["loadFactor"] == factor, (status, result)
    voltages = {row["id"]: row["voltagePu"] for row in result["buses"]}
    lines = {row["id"]: row["loadingPercent"] for row in result["lines"]}
    assert set(voltages) == {"BUS-LOAD", "BUS-SLACK"} and set(lines) == {"LINE-1"}
    expected_voltage, expected_loading = references[factor]
    assert abs(voltages["BUS-SLACK"] - 1) <= 1e-8
    assert abs(voltages["BUS-LOAD"] - expected_voltage) <= 1e-8
    assert abs(lines["LINE-1"] - expected_loading) <= 1e-5
    status, saved = detail(a1, result["runId"])
    assert status == 200 and saved["result"] == result and saved["loadFactor"] == factor
    assert saved["createdAt"].endswith("Z") and saved["status"] == "SUCCESS"
    assert "errorCode" not in saved
    successes.append({"supplied": supplied, "run": result, "detail": saved})
    print(f"PASS U2-01/U2-02/U2-04/U2-08 factor={supplied} runId={result['runId']}")
for field in ("buses", "lines"):
    assert successes[0]["run"][field] == successes[1]["run"][field]

rejected = []
for value in (0.4999, 1.5001, None, False, "1.0"):
    status, error = run(a1, loadFactor=value)
    assert status == 400 and error["error"]["code"] == "INVALID_INPUT"
    rejected.append({"value": value, "http": status, "body": error})
assert page(a1)["totalElements"] == start + len(successes)
print("PASS U2-03/U2-10 five invalid multipliers rejected without history writes")

owned_id = successes[-1]["run"]["runId"]
hidden = {}
for name, token in (("same_tenant", a2), ("other_tenant", b1)):
    assert page(token)["totalElements"] == 0
    response = detail(token, owned_id)
    assert response == detail(token, str(uuid.uuid4()))
    assert response[0] == 404 and response[1]["error"]["code"] == "HISTORY_NOT_FOUND"
    hidden[name] = {"http": response[0], "body": response[1]}
print("PASS U2-11 owns result, both other engineers see empty and indistinguishable 404")

for _ in range(21):
    assert run(a1, loadFactor=1.25)[0] == 200
default = request(history_path, a1)
first = page(a1)
assert default == (200, first)
pages = [page(a1, index) for index in range(first["totalPages"])]
all_rows = [item for response in pages for item in response["data"]]
assert len(all_rows) == first["totalElements"] and len({item["runId"] for item in all_rows}) == len(all_rows)
assert all("result" not in item for item in all_rows)
assert all_rows[:4] == [page(a1, index, 1)["data"][0] for index in range(4)]
assert not pages[-1]["hasNext"] and first["hasNext"]
past = page(a1, first["totalPages"])
assert past == {**first, "data": [], "hasNext": False}
print(f"PASS U2-09 default 20, {len(all_rows)} unique across {len(pages)} pages, past-end page")

output.write_text(json.dumps({"successes": successes, "rejected": rejected, "realOutage": None,
    "hidden": hidden, "pages": pages, "pastEnd": past}, ensure_ascii=False, indent=2))
