"""HA-01 failover collector: two stop/start scenarios, three windows each.

Only project-scoped `docker compose -p ha01 -f deploy/ha01/compose.ha01.yml`
stop/start commands change runtime state; everything else is read-only. Evidence
contains no credentials, headers, cookies or .local content.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import platform
import re
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
import ha01lib  # noqa: E402

COMPOSE_FILE = "deploy/ha01/compose.ha01.yml"
PROJECT = "ha01"
CORE_URL = os.environ.get("HA01_CORE_URL", "http://127.0.0.1:28282")
EVIDENCE_REL = Path("records") / "sprint-3" / "E3" / "20261223-ha01" / "evidence"
ISOLATED_PROJECTS = ("deploy", "sconnect", "sconnect_dev", "sconnect-stack")
SCENARIOS = (("simulation-1", "simulation-2"), ("simulation-2", "simulation-1"))
NORMAL_COUNT = 8
FAULT_COUNT = 12
RECOVERY_DEADLINE = 90.0
OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))
CTX = {"token": None, "core_ip": None, "proxy_name": None}


def utc_now():
    return ha01lib.utc_now()


def parse_ts(value):
    return dt.datetime.fromisoformat(str(value).replace("Z", "+00:00"))


def seconds_between(start, end):
    try:
        return round((parse_ts(end) - parse_ts(start)).total_seconds(), 3)
    except (TypeError, ValueError):
        return None


def compose(*args):
    return ["docker", "compose", "-p", PROJECT, "-f", COMPOSE_FILE, *args]


def run_cmd(cmd, timeout=180, cwd=REPO):
    try:
        result = subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True,
                                encoding="utf-8", errors="replace", timeout=timeout)
        return result.returncode, result.stdout or "", result.stderr or ""
    except subprocess.TimeoutExpired:
        return 124, "", "command timed out"
    except OSError as exc:
        return 127, "", type(exc).__name__


def docker(args, timeout=60):
    return run_cmd(["docker", *args], timeout=timeout)


def http_call(method, path, body=None, tk=None, timeout=10.0):
    data = None if body is None else json.dumps(body).encode("utf-8")
    headers = {"Content-Type": "application/json"}
    if tk:
        headers["X-Authorization"] = "Bearer " + tk
    request = urllib.request.Request(CORE_URL + path, data=data, headers=headers, method=method)
    try:
        with OPENER.open(request, timeout=timeout) as response:
            return response.status, response.read(), None, False
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read(), None, False
    except (TimeoutError, socket.timeout):
        return 0, b"", None, True
    except urllib.error.URLError as exc:
        if isinstance(getattr(exc, "reason", None), (TimeoutError, socket.timeout)):
            return 0, b"", None, True
        return 0, b"", type(exc).__name__, False
    except Exception as exc:  # noqa: BLE001 - transport failure is probe data
        return 0, b"", type(exc).__name__, False


def decode_json(raw):
    try:
        return json.loads(raw.decode("utf-8", "replace"))
    except (ValueError, UnicodeDecodeError, AttributeError):
        return None


def error_code_of(raw):
    data = decode_json(raw)
    if isinstance(data, dict) and isinstance(data.get("error"), dict):
        code = data["error"].get("code")
        if isinstance(code, str):
            return code
    return None


def login_engineer():
    email = os.environ.get("HA01_ENGINEER_EMAIL", "").strip()
    pw = os.environ.get("HA01_ENGINEER_PASSWORD", "")
    if not email or not pw:
        raise RuntimeError("HA01_ENGINEER_EMAIL / HA01_ENGINEER_PASSWORD are required")
    status, raw, _, timed_out = http_call("GET", "/api/noauth/setup/state")
    if status != 200 or timed_out:
        raise RuntimeError("setup state unavailable: HTTP %s" % status)
    state = (decode_json(raw) or {}).get("status")
    if state != "READY":
        raise RuntimeError("setup state is not READY")
    status, raw, _, timed_out = http_call("POST", "/api/auth/login",
                                          {"username": email, "password": pw}, timeout=20.0)
    if status != 200 or timed_out:
        raise RuntimeError("engineer login failed: HTTP %s" % status)
    tk = (decode_json(raw) or {}).get("token")
    if not tk:
        raise RuntimeError("engineer login returned no tk")
    status, raw, _, _ = http_call("GET", "/api/auth/user", tk=tk)
    authority = (decode_json(raw) or {}).get("authority") if status == 200 else None
    if authority != "SIMULATION_ENGINEER":
        raise RuntimeError("login authority is not SIMULATION_ENGINEER")
    return state, tk


def history_page(tk, page, page_size):
    last = "no response"
    for _ in range(4):
        status, raw, _, _ = http_call(
            "GET", "/api/simulation/history?page=%d&pageSize=%d" % (page, page_size), tk=tk)
        if status == 200:
            data = decode_json(raw)
            if isinstance(data, dict):
                return data
            last = "invalid history payload"
        else:
            last = "HTTP %s" % status
        time.sleep(0.5)
    raise RuntimeError("history read failed: %s" % last)


def read_total():
    return int(history_page(CTX["token"], 0, 1).get("totalElements", 0))


def fetch_rows(count):
    rows = []
    page = 0
    while len(rows) < count and page < 10:
        size = min(100, count - len(rows))
        data = history_page(CTX["token"], page, size)
        items = data.get("data") or []
        if not items:
            break
        rows.extend(items)
        page += 1
    return rows[:count]


def fill_run_ids(probes, rows):
    for probe in probes:
        if probe.get("runId") is not None:
            continue
        key = ha01lib._input_key(probe.get("request"))
        matches = [row for row in rows if ha01lib._input_key(row) == key]
        if len(matches) == 1:
            probe["runId"] = matches[0].get("runId")


def send_probe(request_obj, tk, t):
    ts = utc_now()
    clock = time.perf_counter()
    status, raw, client_error, timed_out = http_call(
        "POST", "/api/simulation/run", request_obj, tk=tk, timeout=8.0)
    latency_ms = round((time.perf_counter() - clock) * 1000.0, 1)
    run_id = None
    error_code = None
    data = decode_json(raw) if raw else None
    if isinstance(data, dict):
        if status == 200:
            run_id = data.get("runId")
        if isinstance(data.get("error"), dict):
            error_code = data["error"].get("code")
    elif status != 200:
        error_code = error_code_of(raw)
    return {
        "t": round(t, 3),
        "ts": ts,
        "request": request_obj,
        "httpStatus": status if status else None,
        "errorCode": error_code,
        "clientError": client_error,
        "timedOut": bool(timed_out),
        "latencyMs": latency_ms,
        "runId": run_id,
        "replica": None,
        "method": "POST",
    }


def proxy_lines():
    name = CTX["proxy_name"]
    if not name:
        return []
    rc, out, err = docker(["logs", name], timeout=60)
    if rc != 0:
        raise RuntimeError("proxy log read failed")
    return (out + "\n" + err).splitlines()


def records_between(since, until=None):
    if not CTX["core_ip"]:
        return []
    return ha01lib.select_access_records(proxy_lines(), CTX["core_ip"], since=since, until=until)


def is_ok(probe):
    return (probe.get("httpStatus") == 200 and not probe.get("clientError")
            and not probe.get("timedOut"))


def replica_counts(probes):
    counts = {}
    for probe in probes:
        if is_ok(probe) and probe.get("replica"):
            counts[probe["replica"]] = counts.get(probe["replica"], 0) + 1
    return counts


def finalize_window(probes, tk, before, started_at):
    time.sleep(0.3)
    ended_at = utc_now()
    after = read_total()
    rows = fetch_rows(after - before)
    fill_run_ids(probes, rows)
    ha01lib.attach_replicas(probes, records_between(started_at, ended_at))
    summary = ha01lib.summarize_window(probes)
    history = ha01lib.reconcile_history(probes, rows, total_before=before, total_after=after)
    return {**summary, "startedAt": started_at, "endedAt": ended_at,
            "probes": probes, "history": history}


def run_fixed_window(tk, inputs, gap):
    before = read_total()
    started_at = utc_now()
    t0 = time.perf_counter()
    probes = []
    for index, request_obj in enumerate(inputs):
        if index:
            time.sleep(gap)
        probes.append(send_probe(request_obj, tk, time.perf_counter() - t0))
    return finalize_window(probes, tk, before, started_at)


def recovery_input(index):
    k = index // 2
    if index % 2 == 0:
        return {"caseId": "two-bus-20kv-v1", "loadFactor": round(0.5005 + 0.0005 * k, 4)}
    return {"caseId": "three-bus-20kv-v1", "loads": [
        {"busId": "BUS-A", "pMw": round(0.40 + 0.01 * k, 4), "qMvar": round(0.10 + 0.001 * k, 4)},
        {"busId": "BUS-B", "pMw": round(0.80 + 0.01 * k, 4), "qMvar": round(0.20 + 0.001 * k, 4)},
    ]}


def service_started_at(service):
    """Docker engine timestamp when the restarted container actually started."""
    rc, out, _ = run_cmd(compose("ps", "-q", service))
    if rc != 0 or not out.strip():
        raise RuntimeError("no container for service " + service)
    cid = out.strip().splitlines()[0].strip()
    rc, text, _ = docker(["inspect", "-f", "{{.State.StartedAt}}", cid])
    if rc != 0 or not text.strip():
        raise RuntimeError("cannot inspect start time for " + service)
    return text.strip()


def run_recovery(tk, target, survivor, start_cmd_utc, start_info):
    before = read_total()
    started_at = utc_now()
    t0 = time.perf_counter()
    probes = []
    index = 0
    rejoined_at = None
    timed_out = False
    deadline = time.perf_counter() + RECOVERY_DEADLINE
    while True:
        probes.append(send_probe(recovery_input(index), tk, time.perf_counter() - t0))
        index += 1
        if not is_ok(probes[-1]):
            rejoined_at = None
        time.sleep(0.5)
        # Each `docker logs` call is slow in this environment; checking every
        # third probe keeps probe cadence tight while still attaching all records.
        if len(probes) % 3 == 0:
            try:
                ha01lib.attach_replicas(probes, records_between(start_cmd_utc))
            except RuntimeError:
                pass
            counts = replica_counts(probes)
            if rejoined_at is None:
                if (counts.get(target, 0) >= 2 and counts.get(survivor, 0) >= 1
                        and is_ok(probes[-1])):
                    rejoined_at = len(probes)
            elif len(probes) - rejoined_at >= 3:
                break
        if time.perf_counter() >= deadline:
            timed_out = True
            break
    window = finalize_window(probes, tk, before, started_at)
    target_successes = [probe for probe in probes
                        if is_ok(probe) and probe.get("replica") == target]
    first = target_successes[0]["ts"] if target_successes else None
    second = target_successes[1]["ts"] if len(target_successes) >= 2 else None
    # Query after probing so slow Docker CLI calls cannot delay recovery traffic.
    container_started = service_started_at(target)
    window.update({
        "startCmdUtc": start_cmd_utc,
        "startCmd": start_info,
        "containerStartedAtUtc": container_started,
        # Primary recovery metric excludes Docker CLI/engine queueing before the
        # container actually starts; that control-plane delay is reported separately.
        "secToFirstSuccess": seconds_between(container_started, first) if first else None,
        "secToRejoin": seconds_between(container_started, second) if second else None,
        "secToFirstSuccessFromStartCmd": seconds_between(start_cmd_utc, first) if first else None,
        "secToRejoinFromStartCmd": seconds_between(start_cmd_utc, second) if second else None,
        "recoveryTimedOut": timed_out,
    })
    return window


def run_scenario(target, survivor, tk):
    scenario = {"name": "stop-" + target, "target": target, "survivor": survivor,
                "faultCommand": "", "windows": {},
                "recovery": {"secToFirstSuccess": None, "secToRejoin": None},
                "collectionErrors": []}
    stopped = False
    started = False
    try:
        scenario["windows"]["normal"] = run_fixed_window(tk, ha01lib.build_probe_plan(NORMAL_COUNT), 0.2)
        stop_cmd = compose("stop", target)
        scenario["faultCommand"] = " ".join(stop_cmd)
        stop_utc = utc_now()
        rc, out, err = run_cmd(stop_cmd)
        stop_info = {"command": scenario["faultCommand"], "exitCode": rc,
                     "stdout": out.strip(), "stderr": err.strip(), "stopCmdUtc": stop_utc}
        if rc != 0:
            raise RuntimeError("stop command failed with exit %d" % rc)
        stopped = True
        fault = run_fixed_window(tk, ha01lib.build_probe_plan(FAULT_COUNT), 0.5)
        fault.update({"stopCmdUtc": stop_utc, "stopCmd": stop_info})
        scenario["windows"]["fault"] = fault
        start_cmd = compose("start", target)
        start_utc = utc_now()
        rc, out, err = run_cmd(start_cmd)
        start_completed = utc_now()
        start_info = {"command": " ".join(start_cmd), "exitCode": rc,
                      "stdout": out.strip(), "stderr": err.strip(), "startCmdUtc": start_utc,
                      "startCompletedUtc": start_completed,
                      "startCommandSec": seconds_between(start_utc, start_completed)}
        if rc != 0:
            raise RuntimeError("start command failed with exit %d" % rc)
        started = True
        recovery = run_recovery(tk, target, survivor, start_utc, start_info)
        scenario["windows"]["recovery"] = recovery
        scenario["recovery"] = {
            "secToFirstSuccess": recovery.get("secToFirstSuccess"),
            "secToRejoin": recovery.get("secToRejoin"),
        }
        if recovery.get("recoveryTimedOut"):
            scenario["collectionErrors"].append("recovery polling did not rejoin within %ss" % int(RECOVERY_DEADLINE))
    except Exception as exc:  # noqa: BLE001 - keep partial evidence
        scenario["error"] = "%s: %s" % (type(exc).__name__, exc)
    finally:
        if stopped and not started:
            try:
                fallback = compose("start", target)
                fallback_utc = utc_now()
                rc, out, err = run_cmd(fallback)
                scenario["recoveryFallback"] = {
                    "command": " ".join(fallback), "exitCode": rc,
                    "stdout": out.strip(), "stderr": err.strip(), "startCmdUtc": fallback_utc}
            except Exception as exc:  # noqa: BLE001
                scenario["recoveryFallback"] = {"error": type(exc).__name__}
    return scenario


def parse_network(format_output):
    networks = {}
    for part in format_output.split(";"):
        if "=" in part:
            name, _, ip = part.partition("=")
            networks[name] = ip
    return networks


def describe_service(service):
    rc, out, _ = run_cmd(compose("ps", "-q", service))
    if rc != 0 or not out.strip():
        raise RuntimeError("no container for service " + service)
    cid = out.strip().splitlines()[0].strip()
    rc, text, _ = docker(["inspect", "-f",
                          "{{.Name}}|{{.Config.Image}}|{{range $k, $v := .NetworkSettings.Networks}}{{$k}}={{$v.IPAddress}};{{end}}",
                          cid])
    if rc != 0:
        raise RuntimeError("inspect failed for service " + service)
    name, _, rest = text.strip().partition("|")
    image, _, networks = rest.partition("|")
    return {"name": name.lstrip("/"), "image": image, "networks": parse_network(networks)}


def snapshot_isolation():
    projects = {}
    for project in ISOLATED_PROJECTS:
        name_filter = "label=com.docker.compose.project=" + project
        rc, out, _ = docker(["ps", "-aq", "--filter", name_filter])
        ids = [line.strip() for line in out.splitlines() if line.strip()] if rc == 0 else []
        containers = []
        if ids:
            rc, text, _ = docker(["inspect", "-f", "{{.Id}}|{{.State.Status}}|{{.State.StartedAt}}|{{.Name}}", *ids], timeout=120)
            if rc == 0:
                for line in text.splitlines():
                    parts = line.strip().split("|")
                    if len(parts) == 4:
                        containers.append({"id": parts[0], "status": parts[1],
                                           "startedAt": parts[2], "name": parts[3].lstrip("/")})
        rc, out, _ = docker(["volume", "ls", "-q", "--filter", name_filter])
        volumes = sorted(line.strip() for line in out.splitlines() if line.strip()) if rc == 0 else []
        rc, out, _ = docker(["network", "ls", "--filter", name_filter, "--format", "{{.Name}}"])
        networks = sorted(line.strip() for line in out.splitlines() if line.strip()) if rc == 0 else []
        projects[project] = {"containers": sorted(containers, key=lambda item: item["id"]),
                             "volumes": volumes, "networks": networks}
    return projects


def collect_environment():
    core = describe_service("core")
    proxy = describe_service("proxy")
    sims = {}
    for name in ("simulation-1", "simulation-2"):
        info = describe_service(name)
        sims[name] = {"container": info["name"], "image": info["image"]}
    core_ip = core["networks"].get("ha01_net") or next(
        (ip for ip in core["networks"].values() if ip), "")
    rc, version, _ = docker(["version", "--format", "{{.Server.Version}}"])
    return {
        "coreUrl": CORE_URL,
        "coreContainer": core["name"],
        "coreContainerIp": core_ip,
        "proxyContainer": proxy["name"],
        "simulation": sims,
        "thresholds": dict(ha01lib.DEFAULT_THRESHOLDS),
        "dockerServerVersion": version.strip() if rc == 0 else None,
        "host": {"platform": platform.platform(), "python": platform.python_version(),
                 "cpuCount": os.cpu_count()},
    }


def git_value(*args):
    rc, out, _ = run_cmd(["git", *args], timeout=30)
    return out.strip() if rc == 0 else None


def write_evidence(evidence_dir, label, evidence, access_records):
    evidence_dir.mkdir(parents=True, exist_ok=True)
    json_path = evidence_dir / ("ha01-failover-%s.json" % label)
    access_path = evidence_dir / ("ha01-proxy-access-%s.jsonl" % label)
    access_path.write_text("".join(json.dumps(item, ensure_ascii=False, separators=(",", ":")) + "\n"
                                  for item in access_records), encoding="utf-8")
    json_path.write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return json_path, access_path


def main(argv=None):
    parser = argparse.ArgumentParser(description="HA-01 failover evidence collector")
    parser.add_argument("--label", default="run")
    parser.add_argument("--evidence-dir", default="")
    args = parser.parse_args(argv)
    label = args.label
    if not re.fullmatch(r"[a-z0-9-]+", label):
        print("collect_ha01: label must match [a-z0-9-]+", file=sys.stderr)
        return 2
    evidence_dir = Path(args.evidence_dir).resolve() if args.evidence_dir else REPO / EVIDENCE_REL
    json_path = evidence_dir / ("ha01-failover-%s.json" % label)
    access_path = evidence_dir / ("ha01-proxy-access-%s.jsonl" % label)
    if json_path.exists() or access_path.exists():
        print("collect_ha01: evidence for label %r already exists; choose another label" % label,
              file=sys.stderr)
        return 2

    started = utc_now()
    evidence = {
        "schema": "ha01-failover/v1",
        "task": "E3-HA01-20261223",
        "issue": 67,
        "label": label,
        "baseline": {"archive": "77d23d4", "businessCandidate": "8d740a1",
                     "worktreeHead": git_value("rev-parse", "HEAD")},
        "startedAt": started,
        "finishedAt": None,
        "environment": {},
        "provisioning": {},
        "isolation": {"before": None, "after": None, "unchanged": None},
        "scenarios": [],
        "firstFailure": None,
        "adjustments": [],
        "singlePoints": [
            "proxy: single instance; health routing and one retry only, no host port",
            "core: single instance with one PostgreSQL/Redis dependency set",
            "postgres/redis: single project-local instances without replicas",
            "docker host: single machine; no cross-host failover",
        ],
        "passed": False,
        "failures": [],
    }
    lines = []
    errors = []
    before = None
    after = None
    unchanged = False
    try:
        before = snapshot_isolation()
        evidence["isolation"]["before"] = before
        environment = collect_environment()
        evidence["environment"] = environment
        CTX["core_ip"] = environment["coreContainerIp"]
        CTX["proxy_name"] = environment["proxyContainer"]
        state, tk = login_engineer()
        CTX["token"] = tk
        evidence["provisioning"] = {"setupState": state, "loginRole": "SIMULATION_ENGINEER",
                                    "loginAuthority": "SIMULATION_ENGINEER"}
        for target, survivor in SCENARIOS:
            evidence["scenarios"].append(run_scenario(target, survivor, tk))
    except Exception as exc:  # noqa: BLE001 - partial evidence is still written
        errors.append({"scenario": None, "code": "COLLECTION_ERROR",
                       "message": "%s: %s" % (type(exc).__name__, exc)})
    finally:
        try:
            if before is not None:
                after = snapshot_isolation()
                evidence["isolation"]["after"] = after
                unchanged = after == before
            evidence["isolation"]["unchanged"] = bool(unchanged)
        except Exception as exc:  # noqa: BLE001
            errors.append({"scenario": None, "code": "ISOLATION_SNAPSHOT",
                           "message": type(exc).__name__})
        try:
            if CTX["proxy_name"]:
                lines = proxy_lines()
        except Exception as exc:  # noqa: BLE001
            errors.append({"scenario": None, "code": "PROXY_LOG_READ",
                           "message": type(exc).__name__})
        finished = utc_now()
        failures = list(errors)
        for scenario in evidence["scenarios"]:
            scenario["isolationUnchanged"] = bool(unchanged)
            try:
                scenario_failures = ha01lib.evaluate_scenario(scenario)
            except Exception as exc:  # noqa: BLE001
                scenario_failures = [{"code": "EVALUATION_ERROR", "message": type(exc).__name__}]
            for message in scenario.get("collectionErrors", []):
                scenario_failures.append({"code": "COLLECTION_ERROR", "message": message})
            scenario["failures"] = scenario_failures
            scenario["passed"] = not scenario_failures
            for failure in scenario_failures:
                failures.append({"scenario": scenario["name"], **failure})
        for scenario in evidence["scenarios"]:
            for window_name in ("normal", "fault", "recovery"):
                window = scenario.get("windows", {}).get(window_name) or {}
                if window.get("firstFailure") is not None and evidence["firstFailure"] is None:
                    evidence["firstFailure"] = window["firstFailure"]
        access_records = []
        try:
            if lines and CTX["core_ip"]:
                access_records = ha01lib.select_access_records(
                    lines, CTX["core_ip"], since=started, until=finished)
        except Exception as exc:  # noqa: BLE001
            failures.append({"scenario": None, "code": "ACCESS_LOG_SELECT",
                             "message": type(exc).__name__})
        evidence["finishedAt"] = finished
        evidence["failures"] = failures
        evidence["passed"] = bool(
            unchanged is True and len(evidence["scenarios"]) == 2
            and all(item.get("passed") for item in evidence["scenarios"])
            and not failures)
        try:
            json_path, access_path = write_evidence(evidence_dir, label, evidence, access_records)
            print("collect_ha01: wrote %s and %s (passed=%s)" % (
                json_path.name, access_path.name, evidence["passed"]))
        except OSError as exc:
            print("collect_ha01: cannot write evidence: %s" % type(exc).__name__, file=sys.stderr)
            return 1
        if evidence["failures"]:
            for failure in evidence["failures"][:12]:
                print("collect_ha01: failure %s %s" % (
                    failure.get("scenario") or "-", failure.get("code")), file=sys.stderr)
        return 0 if evidence["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
