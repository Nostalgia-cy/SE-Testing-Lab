"""Provision disposable Sprint 2 accounts through the real core HTTP API.

Passwords and tokens are kept in a private local file and are never printed. The
fixture has two tenants, two engineers in tenant A, one engineer in tenant B,
plus the existing administrator and customer roles for regression checks.
"""
import json
import os
import secrets
import sys
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import parse_qs, urlsplit
from urllib.request import Request, urlopen


BASE = os.environ["CORE_URL"].rstrip("/")
OUTPUT = Path(os.environ["ACCOUNTS_FILE"])
MISSING = object()


def request(method, path, data=MISSING, token=None, expected=200):
    headers = {"Content-Type": "application/json"}
    if token:
        headers["X-Authorization"] = "Bearer " + token
    payload = None if data is MISSING else json.dumps(data).encode()
    req = Request(BASE + path, data=payload, headers=headers, method=method)
    try:
        with urlopen(req, timeout=90) as response:
            status = response.status
            raw = response.read()
    except HTTPError as error:
        status = error.code
        raw = error.read()
    if status != expected:
        raise SystemExit(f"FAIL {method} {path.split('?')[0]}: expected {expected}, received {status}")
    if not raw:
        return None
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return raw.decode()


def password():
    return secrets.token_urlsafe(24) + "1aA!"


def login(email, secret):
    return request("POST", "/api/auth/login", {"username": email, "password": secret})["token"]


def create_user(name, authority, actor, tenant=None, customer=None):
    email = name + "@b2.example.invalid"
    secret = password()
    user = {"email": email, "authority": authority}
    if tenant:
        user["tenantId"] = tenant
    if customer:
        user["customerId"] = customer
    saved = request("POST", "/api/user?sendActivationMail=false", user, actor)
    user_id = saved["id"]["id"]
    link = request("GET", "/api/user/" + user_id + "/activationLink", token=actor)
    activation = parse_qs(urlsplit(link).query)["activateToken"][0]
    request("POST", "/api/noauth/activate?sendActivationMail=false",
            {"activateToken": activation, "password": secret})
    token = login(email, secret)
    profile = request("GET", "/api/auth/user", token=token)
    if profile["authority"] != authority:
        raise SystemExit(f"FAIL {name}: token authority mismatch")
    print(f"PASS provision and login {name} as {authority}")
    result = {"email": email, "password": secret, "authority": authority, "user_id": user_id}
    if tenant:
        result["tenant_id"] = tenant["id"]
    return result


state = request("GET", "/api/noauth/setup/state", expected=200)
if state.get("status") == "ACCOUNT_REQUIRED" or "ACCOUNT_REQUIRED" in state.values():
    root_secret = password()
    root_email = "root@b2.example.invalid"
    request("POST", "/api/noauth/setup/complete",
            {"email": root_email, "password": root_secret, "loadDemo": False})
    login(root_email, root_secret)
    sys_admin = {"email": root_email, "password": root_secret, "authority": "SYS_ADMIN"}
    print("PASS provision and login sys_admin as SYS_ADMIN")
    OUTPUT.write_text(json.dumps({"sys_admin": sys_admin}))
    os.chmod(OUTPUT, 0o600)
else:
    raise SystemExit("FAIL expected a fresh disposable database")

root_token = login(sys_admin["email"], sys_admin["password"])
tenant_a = request("POST", "/api/tenant", {"title": "Sprint 2 tenant A"}, root_token)["id"]
tenant_b = request("POST", "/api/tenant", {"title": "Sprint 2 tenant B"}, root_token)["id"]

admin_a = create_user("tenant-admin-a", "TENANT_ADMIN", root_token, tenant=tenant_a)
admin_b = create_user("tenant-admin-b", "TENANT_ADMIN", root_token, tenant=tenant_b)
token_a = login(admin_a["email"], admin_a["password"])
token_b = login(admin_b["email"], admin_b["password"])

customer_id = request("POST", "/api/customer", {"title": "Sprint 2 customer"}, token_a)["id"]
customer = create_user("customer-a", "CUSTOMER_USER", token_a, customer=customer_id)

engineer_a1 = create_user("engineer-a1", "SIMULATION_ENGINEER", token_a, tenant=tenant_a)
engineer_a2 = create_user("engineer-a2", "SIMULATION_ENGINEER", token_a, tenant=tenant_a)
engineer_b1 = create_user("engineer-b1", "SIMULATION_ENGINEER", token_b, tenant=tenant_b)

accounts = {
    "sys_admin": sys_admin,
    "tenant_admin_a": admin_a,
    "tenant_admin_b": admin_b,
    "customer_a": customer,
    "engineer_a1": engineer_a1,
    "engineer_a2": engineer_a2,
    "engineer_b1": engineer_b1,
}
OUTPUT.write_text(json.dumps(accounts, indent=2))
os.chmod(OUTPUT, 0o600)
print("PASS isolated two-tenant account fixture saved without printing credentials")
