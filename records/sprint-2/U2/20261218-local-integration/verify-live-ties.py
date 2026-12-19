"""Find same-millisecond acceptance times using only ordinary authenticated runs."""
import collections
import concurrent.futures
import json
import os
import threading
from pathlib import Path
from urllib.request import Request, urlopen

base = os.environ["CORE_URL"]
account = json.loads(Path(os.environ["ACCOUNTS_FILE"]).read_text())["engineer_a1"]
def call(path, body=None, token=None):
    headers = {"Content-Type": "application/json"}
    if token:
        headers["X-Authorization"] = "Bearer " + token
    req = Request(base + path, None if body is None else json.dumps(body).encode(), headers)
    with urlopen(req, timeout=20) as response:
        return json.load(response)

token = call("/api/auth/login", {"username": account["email"], "password": account["password"]})["token"]
history = "/api/simulation/history"
records = []
size = 12
for attempt in range(3):
    barrier = threading.Barrier(size)
    def submit(_):
        barrier.wait(timeout=10)
        return call("/api/simulation/run", {"caseId": "two-bus-20kv-v1", "loadFactor": 1.25}, token)["runId"]
    with concurrent.futures.ThreadPoolExecutor(max_workers=size) as pool:
        ids = set(pool.map(submit, range(size)))
    assert len(ids) == size
    page = call(history + "?pageSize=100", token=token)["data"]
    records.extend(row for row in page if row["runId"] in ids)
    assert all(row["status"] == "SUCCESS" for row in records)
    grouped = collections.defaultdict(list)
    for i, row in enumerate(page):
        if row in records:
            grouped[row["createdAt"]].append((i, row["runId"]))
    ties = [(time, group) for time, group in grouped.items() if len(group) > 1]
    if ties:
        break
else:
    raise SystemExit("All acceptance timestamps were distinct after 36 runs.")

for time, group in ties:
    expected = sorted((id for _, id in group), reverse=True)
    assert [id for _, id in group] == expected
    paged = [call(f"{history}?page={index}&pageSize=1", token=token)["data"][0]["runId"] for index, _ in group]
    assert paged == expected
    print("PASS U2-09 real simultaneous runs", time, *expected)
Path(os.environ["TIE_EVIDENCE"]).write_text(json.dumps({"sameMilliseconds": ties, "realSummaries": records}, indent=2))
