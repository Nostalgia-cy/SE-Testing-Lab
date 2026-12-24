"""HA-01 deployment helper: `up` (seed + install + start) and `provision` (accounts).

Project/repo paths are derived from this file. No credentials are read from disk
or printed; account credentials come only from HA01_* environment variables.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
COMPOSE_FILE = os.path.join(REPO, "deploy", "ha01", "compose.ha01.yml")
PROJECT = "ha01"
BUILDER = "se-testing-lab/builder:jdk25-node22"
SIMULATION = "se-testing-lab/simulation:sprint3-e8eed90"
CORE_URL = os.environ.get("HA01_CORE_URL", "http://127.0.0.1:28282")
TENANT_TITLE = os.environ.get("HA01_TENANT_TITLE", "HA-01 isolation tenant")


class DeployError(RuntimeError):
    pass


def compose_cmd(*args):
    return ["docker", "compose", "-p", PROJECT, "-f", COMPOSE_FILE, *args]


def run(cmd, *, capture=False, check=True, timeout=900, cwd=REPO):
    if capture:
        result = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout)
        if check and result.returncode != 0:
            raise DeployError("command failed (%d): %s" % (result.returncode, " ".join(cmd[:4])))
        return result
    result = subprocess.run(cmd, cwd=cwd, timeout=timeout)
    if check and result.returncode != 0:
        raise DeployError("command failed (%d): %s" % (result.returncode, " ".join(cmd[:4])))
    return result


def ensure_image(image):
    result = subprocess.run(["docker", "image", "inspect", image], cwd=REPO,
                            capture_output=True, text=True)
    if result.returncode != 0:
        raise DeployError("local image missing: %s (not pulling)" % image)


def ensure_volume(name):
    result = subprocess.run(["docker", "volume", "inspect", name], cwd=REPO,
                            capture_output=True, text=True)
    if result.returncode != 0:
        run(["docker", "volume", "create", name], capture=True)


def container_id(service):
    result = run(compose_cmd("ps", "-q", service), capture=True)
    value = result.stdout.strip().splitlines()
    if not value or not value[0].strip():
        raise DeployError("no container for service " + service)
    return value[0].strip()


def wait_healthy(service, timeout=120):
    cid = container_id(service)
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        result = subprocess.run(
            ["docker", "inspect", "-f", "{{if .State.Health}}{{.State.Health.Status}}{{else}}{{.State.Status}}{{end}}", cid],
            cwd=REPO, capture_output=True, text=True)
        if result.returncode == 0 and result.stdout.strip() == "healthy":
            return
        time.sleep(1.0)
    raise DeployError("service %s did not become healthy in %ss" % (service, timeout))


def seed_volumes():
    ensure_volume("ha01_backend-source")
    ensure_volume("ha01_maven-cache")
    for source in ("deploy_backend-source", "deploy_maven-cache"):
        probe = subprocess.run(["docker", "volume", "inspect", source], cwd=REPO,
                               capture_output=True, text=True)
        if probe.returncode != 0:
            raise DeployError("%s volume missing; build the deployment backend first" % source)
    # One-time read-only bootstrap into our own volumes; nothing is written back
    # to the deploy project and runtime only ever uses ha01_* volumes.
    command = ["docker", "run", "--rm", "--pull", "never",
               "-v", "deploy_backend-source:/from:ro",
               "-v", "ha01_backend-source:/to",
               "-v", "deploy_maven-cache:/fromm2:ro",
               "-v", "ha01_maven-cache:/tom2",
               "--entrypoint", "bash", BUILDER, "-lc",
               "set -e; cp -a /from/. /to/; test -f /to/script/deploy/install.sh; "
               "test -d /to/deliverable/core/src/application/target/classes; "
               "if [ ! -d /tom2/org ]; then cp -a /fromm2/. /tom2/; fi"]
    print("[ha01] seeding ha01_backend-source and ha01_maven-cache from read-only deploy volumes")
    run(command)


def database_tables():
    result = run(compose_cmd("exec", "-T", "postgres", "psql", "-U", "postgres",
                             "-d", "sconnect_ha01", "-tAc",
                             "SELECT count(*) FROM information_schema.tables WHERE table_schema='public'"),
                 capture=True, check=False, timeout=30)
    if result.returncode != 0:
        return None
    text = result.stdout.strip()
    return int(text) if text.isdigit() else None


def setup_state(timeout=300):
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    deadline = time.monotonic() + timeout
    last = "no response"
    while time.monotonic() < deadline:
        try:
            with opener.open(CORE_URL + "/api/noauth/setup/state", timeout=5) as response:
                if response.status == 200:
                    data = json.loads(response.read().decode("utf-8"))
                    if isinstance(data, dict) and data.get("status") in ("READY", "ACCOUNT_REQUIRED"):
                        return data["status"]
                    last = "unexpected state payload"
                else:
                    last = "HTTP %s" % response.status
        except (urllib.error.URLError, OSError, ValueError):
            last = "connection pending"
        time.sleep(2.0)
    raise DeployError("core setup endpoint not ready after %ss (%s)" % (timeout, last))


def command_up(_args):
    ensure_image(BUILDER)
    ensure_image(SIMULATION)
    for image in (os.environ.get("HA01_POSTGRES_IMAGE", "postgres:16-alpine"),
                  os.environ.get("HA01_REDIS_IMAGE", "redis:7-alpine")):
        ensure_image(image)
    seed_volumes()
    print("[ha01] starting postgres and redis")
    run(compose_cmd("up", "-d", "--pull", "never", "--no-build", "postgres", "redis"))
    wait_healthy("postgres")
    wait_healthy("redis")
    tables = None
    for _ in range(60):
        tables = database_tables()
        if tables is not None:
            break
        time.sleep(1.0)
    if tables is None:
        raise DeployError("cannot inspect sconnect_ha01; check project postgres")
    if tables == 0:
        print("[ha01] empty sconnect_ha01: running installer in project network")
        run(compose_cmd("--profile", "setup", "run", "--rm", "installer"))
    else:
        print("[ha01] sconnect_ha01 already initialized (%d tables); installer skipped" % tables)
    print("[ha01] starting core, proxy and simulation replicas")
    run(compose_cmd("up", "-d", "--pull", "never", "--no-build"))
    status = setup_state()
    print("[ha01] core setup state: " + status)
    return 0


class ApiError(RuntimeError):
    pass


class Api:
    def __init__(self, base_url):
        self.base = base_url.rstrip("/")
        self.opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))

    def call(self, method, path, body=None, tk=None, expected=(200, 201), raw=False, timeout=60):
        data = None if body is None else json.dumps(body).encode("utf-8")
        headers = {"Content-Type": "application/json"}
        if tk:
            headers["X-Authorization"] = "Bearer " + tk
        request = urllib.request.Request(self.base + path, data=data, headers=headers, method=method)
        try:
            with self.opener.open(request, timeout=timeout) as response:
                status = response.status
                payload = response.read()
        except urllib.error.HTTPError as exc:
            status = exc.code
            payload = exc.read()
        except (urllib.error.URLError, OSError):
            raise ApiError("%s %s: connection failed" % (method, path.split("?")[0]))
        if status not in expected:
            raise ApiError("%s %s: HTTP %s" % (method, path.split("?")[0], status))
        if raw:
            return payload.decode("utf-8", "replace")
        if not payload:
            return None
        try:
            return json.loads(payload.decode("utf-8"))
        except ValueError:
            return payload.decode("utf-8", "replace")

    def try_login(self, email, pw):
        try:
            data = self.call("POST", "/api/auth/login", {"username": email, "password": pw})
        except ApiError:
            return None
        return data.get("token") if isinstance(data, dict) else None

    def login(self, email, pw):
        tk = self.try_login(email, pw)
        if not tk:
            raise ApiError("login failed")
        return tk

    def profile(self, tk):
        return self.call("GET", "/api/auth/user", tk=tk)


def id_of(value):
    if isinstance(value, dict):
        inner = value.get("id")
        if isinstance(inner, dict):
            return inner.get("id")
        return inner or value.get("uuid")
    return value


def env_pair(prefix):
    email = os.environ.get(prefix + "_EMAIL", "").strip()
    pw = os.environ.get(prefix + "_PASSWORD", "")
    if not email or not pw:
        raise DeployError("missing environment pair %s_EMAIL / %s_PASSWORD" % (prefix, prefix))
    return email, pw


def activate(api, user_id, pw, actor_tk):
    link = api.call("GET", "/api/user/%s/activationLink" % user_id, tk=actor_tk, raw=True).strip().strip('"')
    query = urllib.parse.urlsplit(link).query
    tk = urllib.parse.parse_qs(query).get("activateToken", [None])[0]
    if not tk:
        raise ApiError("activation link missing token")
    api.call("POST", "/api/noauth/activate?sendActivationMail=false",
             {"activateToken": tk, "password": pw})


def find_user(api, actor_tk, tenant_id, email, authority):
    query = urllib.parse.urlencode({"pageSize": 100, "page": 0, "textSearch": email})
    if authority == "TENANT_ADMIN":
        # SYS_ADMIN-only endpoint used while an administrator creates a tenant admin.
        path = "/api/tenant/%s/users?%s" % (tenant_id, query)
    else:
        # Tenant-scoped user search for the tenant administrator creating an engineer.
        path = "/api/users/info?" + query
    page = api.call("GET", path, tk=actor_tk)
    for item in (page or {}).get("data", []):
        if isinstance(item, dict) and str(item.get("email", "")).lower() == email.lower():
            return item
    return None


def ensure_account(api, role, email, pw, authority, actor_tk, tenant_id):
    tk = api.try_login(email, pw)
    if tk:
        profile = api.profile(tk)
        if not isinstance(profile, dict) or profile.get("authority") != authority:
            raise ApiError("%s exists with different authority" % role)
        return tk, "existing"
    existing = find_user(api, actor_tk, tenant_id, email, authority)
    if existing:
        activate(api, id_of(existing.get("id")), pw, actor_tk)
        state = "activated"
    else:
        body = {"email": email, "authority": authority}
        if authority == "TENANT_ADMIN":
            # User.tenantId is a TenantId object (entityType + id), not a bare UUID string.
            body["tenantId"] = {"id": tenant_id, "entityType": "TENANT"}
        saved = api.call("POST", "/api/user?sendActivationMail=false", body, tk=actor_tk)
        activate(api, id_of(saved.get("id")), pw, actor_tk)
        state = "created"
    tk = api.login(email, pw)
    profile = api.profile(tk)
    if not isinstance(profile, dict) or profile.get("authority") != authority:
        raise ApiError("%s authority verification failed" % role)
    return tk, state


def find_tenant(api, tk, title):
    query = urllib.parse.urlencode({"pageSize": 100, "page": 0, "textSearch": title})
    page = api.call("GET", "/api/tenants?" + query, tk=tk)
    for item in (page or {}).get("data", []):
        if isinstance(item, dict) and item.get("title") == title:
            return id_of(item.get("id"))
    return None


def command_provision(_args):
    a_mail, a_pw = env_pair("HA01_ADMIN")
    t_mail, t_pw = env_pair("HA01_TENANT_ADMIN")
    e_mail, e_pw = env_pair("HA01_ENGINEER")
    api = Api(CORE_URL)
    state = api.call("GET", "/api/noauth/setup/state").get("status")
    if state == "ACCOUNT_REQUIRED":
        api.call("POST", "/api/noauth/setup/complete",
                 {"email": a_mail, "password": a_pw, "loadDemo": False})
        print("provision: setup=completed")
    elif state != "READY":
        raise DeployError("unexpected setup state")
    admin_tk = api.try_login(a_mail, a_pw)
    if not admin_tk:
        raise ApiError("admin login failed; existing instance was not modified")
    if api.profile(admin_tk).get("authority") != "SYS_ADMIN":
        raise ApiError("admin account authority mismatch")
    tenant_id = find_tenant(api, admin_tk, TENANT_TITLE)
    if tenant_id:
        tenant_state = "existing"
    else:
        tenant_id = id_of(api.call("POST", "/api/tenant", {"title": TENANT_TITLE}, tk=admin_tk).get("id"))
        tenant_state = "created"
    _, tenant_admin_state = ensure_account(api, "tenant-admin", t_mail, t_pw,
                                           "TENANT_ADMIN", admin_tk, tenant_id)
    tenant_admin_tk = api.login(t_mail, t_pw)
    _, engineer_state = ensure_account(api, "engineer", e_mail, e_pw,
                                       "SIMULATION_ENGINEER", tenant_admin_tk, tenant_id)
    print("provision: setup=%s admin=SYS_ADMIN tenant=%s tenant-admin=%s engineer=%s" % (
        state, tenant_state, tenant_admin_state, engineer_state))
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description="HA-01 isolated deployment helper")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("up", help="copy backend source, install once, start the isolated stack")
    sub.add_parser("provision", help="create isolated admin/tenant/engineer accounts idempotently")
    args = parser.parse_args(argv)
    try:
        if args.command == "up":
            return command_up(args)
        return command_provision(args)
    except DeployError as exc:
        print("ha01 %s failed: %s" % (args.command, exc), file=sys.stderr)
        return 1
    except ApiError as exc:
        print("ha01 provision failed: %s" % exc, file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
