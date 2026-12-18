"""Real HTTP regression for class-typing and authorization defects in Issue #31.

No passwords or bearer tokens are printed. DB count requires a disposable database and the local JDBC probe.
"""
import json
import os
import secrets
import subprocess
import sys
import time
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import parse_qs, urlsplit
from urllib.request import Request, urlopen

BASE = os.environ["CORE_URL"].rstrip("/")
ACCOUNTS = json.loads(Path(os.environ["ACCOUNTS_FILE"]).read_text())
MISSING = object()


def http(method, path, body=MISSING, token=None, raw=None, content_type="application/json", accept="application/json"):
    headers = {}
    if accept:
        headers["Accept"] = accept
    if content_type:
        headers["Content-Type"] = content_type
    if token:
        headers["X-Authorization"] = "Bearer " + token
    if raw is not None:
        payload = raw
    elif body is MISSING:
        payload = None
    else:
        payload = json.dumps(body, ensure_ascii=False).encode()
    try:
        with urlopen(Request(BASE + path, data=payload, headers=headers, method=method), timeout=30) as response:
            data = response.read()
            status = response.status
    except HTTPError as error:
        data = error.read()
        status = error.code
    try:
        parsed = json.loads(data) if data else None
    except (UnicodeDecodeError, json.JSONDecodeError):
        parsed = None
    return status, parsed, data.decode(errors="replace")


def expect(label, actual, expected):
    if actual != expected:
        raise AssertionError(f"{label}: expected {expected!r}, received {actual!r}")
    print(f"PASS {label}")


def login(name):
    account = ACCOUNTS[name]
    status, body, _ = http("POST", "/api/auth/login", {
        "username": account["email"], "password": account["password"],
    })
    expect(name + " login", status, 200)
    return body["token"], account


def db_user_count():
    output = subprocess.check_output([
        "java", "-cp", os.environ["POSTGRES_JAR"], os.environ["SQL_PROBE_JAVA"],
        os.environ["DB_NAME"], "select count(*) from sc_user",
    ], text=True).strip()
    return int(output)


def assert_safe_400(label, result):
    status, body, raw = result
    if status != 400:
        raise AssertionError(f"{label}: expected safe HTTP 400, received status={status}, body={raw}")
    expect(label + " fixed message", body.get("message") if isinstance(body, dict) else None, "Invalid request body")
    expect(label + " errorCode", body.get("errorCode") if isinstance(body, dict) else None, 31)
    lowered = raw.lower()
    for marker in ("textnode", "objectnode", "jackson", "exception", "java.", "stack", "trace", "http://"):
        if marker in lowered:
            raise AssertionError(f"{label}: response leaked {marker!r}: {raw}")
    print(f"PASS {label} returned safe HTTP 400 BAD_REQUEST_PARAMS without parser internals")


tokens, tenant_ids = {}, {}
for role in ("sys_admin", "customer_a", "tenant_admin_a", "tenant_admin_b"):
    tokens[role], account = login(role)
    if "tenant_id" in account:
        tenant_ids[role] = account["tenant_id"]
tenant_ids["sys_admin"] = ACCOUNTS["tenant_admin_a"]["tenant_id"]
before = db_user_count()
print(f"BASELINE database user count={before}")

# Each of these payloads reaches message conversion before controller authorization or business validation.
other = ACCOUNTS["engineer_b1"]["tenant_id"]
malformed = [
    ("tenantId UUID string", ("{\"email\":\"bad-string@b2.example.invalid\",\"authority\":\"SIMULATION_ENGINEER\",\"tenantId\":\"" + other + "\"}").encode()),
    ("tenantId number", b'{"email":"bad-number@b2.example.invalid","authority":"SIMULATION_ENGINEER","tenantId":123}'),
    ("tenantId array", b'{"email":"bad-array@b2.example.invalid","authority":"SIMULATION_ENGINEER","tenantId":[]}'),
    ("tenantId object with invalid UUID", b'{"email":"bad-object@b2.example.invalid","authority":"SIMULATION_ENGINEER","tenantId":{"id":"not-a-uuid","entityType":"TENANT"}}'),
    ("malformed JSON syntax", b'{"tenantId":'),
]
for role in ("customer_a", "tenant_admin_a", "sys_admin"):
    for label, raw in malformed:
        assert_safe_400(f"{role}: {label}", http("POST", "/api/user?sendActivationMail=false", raw=raw, token=tokens[role]))
after_malformed = db_user_count()
expect("malformed bodies create no accounts", after_malformed, before)

foreign_tenants = {
    "customer_a": ACCOUNTS["engineer_b1"]["tenant_id"],
    "tenant_admin_a": ACCOUNTS["engineer_b1"]["tenant_id"],
    "tenant_admin_b": ACCOUNTS["engineer_a1"]["tenant_id"],
    "sys_admin": ACCOUNTS["engineer_b1"]["tenant_id"],
}
for role, foreign_tenant in foreign_tenants.items():
    payload = {
        "email": f"denied-{role}-{int(time.time())}@b2.example.invalid",
        "authority": "SIMULATION_ENGINEER",
        "tenantId": {"id": foreign_tenant, "entityType": "TENANT"},
    }
    status, body, raw = http("POST", "/api/user?sendActivationMail=false", payload, token=tokens[role])
    if status != 403:
        raise AssertionError(f"{role} other tenant: expected403, received {status}: {raw}")
    expect(role + " valid foreign tenant object denied", (status, body.get("errorCode")), (403, 20))
after_denied = db_user_count()
expect("authorization and cross-tenant denials create no accounts", after_denied, before)

suffix = os.environ.get("RUN_TAG", str(int(time.time())))
email = f"issue31-same-tenant-{suffix}@b2.example.invalid"
status, saved, raw = http("POST", "/api/user?sendActivationMail=false", {
    "email": email, "authority": "SIMULATION_ENGINEER",
}, token=tokens["tenant_admin_a"])
if status != 200:
    raise AssertionError(f"same-tenant create: expected200, received {status}: {raw}")
expect("owning tenant admin creates engineer without tenantId", status, 200)
expect("created user assigned caller tenant", saved["tenantId"]["id"], tenant_ids["tenant_admin_a"])
expect("created user authority", saved["authority"], "SIMULATION_ENGINEER")
after_create = db_user_count()
expect("one accepted request adds one account", after_create, before + 1)

user_id = saved["id"]["id"]
status, link, raw = http("GET", f"/api/user/{user_id}/activationLink", token=tokens["tenant_admin_a"], accept="*/*")
expect("activation link for new engineer", status, 200)
activate_token = parse_qs(urlsplit(link if isinstance(link, str) else raw.strip('"')).query)["activateToken"][0]
secret = secrets.token_urlsafe(24) + "1aA!"
status, _, raw = http("POST", "/api/noauth/activate?sendActivationMail=false", {
    "activateToken": activate_token, "password": secret,
})
expect("activate new engineer", status, 200)
status, session, _ = http("POST", "/api/auth/login", {"username": email, "password": secret})
expect("new engineer password login", status, 200)
status, profile, _ = http("GET", "/api/auth/user", token=session["token"])
expect("new engineer token role", (status, profile.get("authority")), (200, "SIMULATION_ENGINEER"))

explicit_email = f"issue31-own-object-{suffix}@b2.example.invalid"
status, saved_explicit, raw = http("POST", "/api/user?sendActivationMail=false", {
    "email": explicit_email,
    "authority": "SIMULATION_ENGINEER",
    "tenantId": {"id": tenant_ids["tenant_admin_a"], "entityType": "TENANT"},
}, token=tokens["tenant_admin_a"])
if status != 200:
    raise AssertionError(f"explicit own tenant object: expected200, received {status}: {raw}")
expect("owning tenant admin explicit own tenant object accepted", status, 200)
expect("explicit tenant object normalized to caller tenant", saved_explicit["tenantId"]["id"], tenant_ids["tenant_admin_a"])
expect("second accepted request adds one account", db_user_count(), before + 2)

print("SUMMARY Issue #31 safe 400, authorization 403, same-tenant creation and account-count checks passed")
