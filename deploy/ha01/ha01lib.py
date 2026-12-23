"""HA-01 pure logic: health routing, probe planning, window statistics and reconciliation.

No Docker, network, filesystem or credential access. Imported by proxy.py,
deploy_ha01.py, collect_ha01.py and offline unittest.
"""
from __future__ import annotations

import copy
import datetime as dt
import json
from collections import Counter, defaultdict

ACCESS_SCHEMA = "ha01-access/v1"
ACCESS_FIELDS = ("schema", "ts", "seq", "client", "method", "path", "upstream",
                 "status", "outcome", "errorCode", "durationMs", "request")
SIMULATION_UNAVAILABLE = "SIMULATION_UNAVAILABLE"
SIMULATION_TIMEOUT = "SIMULATION_TIMEOUT"

DEFAULT_THRESHOLDS = {
    "normal_min_requests": 8,
    "normal_success_rate": 1.0,
    "normal_min_success_per_replica": 2,
    "fault_min_success_rate": 0.9,
    "fault_max_unavailable_sec": 3.0,
    "fault_max_first_failure_sec": 3.0,
    "recovery_success_rate": 1.0,
    "recovery_min_recovered_success": 2,
    "recovery_max_sec_to_first_success": 15.0,
    "recovery_max_sec_to_rejoin": 20.0,
}


def utc_now():
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


class HealthRouter:
    """Round-robin across healthy upstreams with consecutive-result thresholds."""

    def __init__(self, upstreams, *, probe_interval=0.5, failure_threshold=1,
                 success_threshold=1):
        names = [str(name) for name in upstreams]
        if not names:
            raise ValueError("at least one upstream is required")
        if failure_threshold < 1 or success_threshold < 1:
            raise ValueError("thresholds must be >= 1")
        self.upstreams = names
        self.probe_interval = float(probe_interval)
        self.failure_threshold = int(failure_threshold)
        self.success_threshold = int(success_threshold)
        self._cursor = 0
        self._state = {name: {"healthy": True, "failures": 0, "successes": 0}
                       for name in names}

    def next_upstream(self):
        total = len(self.upstreams)
        for offset in range(total):
            index = (self._cursor + offset) % total
            name = self.upstreams[index]
            if self._state[name]["healthy"]:
                self._cursor = (index + 1) % total
                return name
        return None

    def report(self, upstream, ok):
        state = self._state.get(str(upstream))
        if state is None:
            return
        if ok:
            state["failures"] = 0
            state["successes"] += 1
            if not state["healthy"] and state["successes"] >= self.success_threshold:
                state["healthy"] = True
        else:
            state["successes"] = 0
            state["failures"] += 1
            if state["healthy"] and state["failures"] >= self.failure_threshold:
                state["healthy"] = False

    def healthy(self):
        return {name: state["healthy"] for name, state in self._state.items()}

    def snapshot(self):
        return {
            "upstreams": [dict(name=name, **self._state[name]) for name in self.upstreams],
            "cursor": self._cursor,
            "probeInterval": self.probe_interval,
            "failureThreshold": self.failure_threshold,
            "successThreshold": self.success_threshold,
        }


def build_probe_plan(count=8):
    """Unique inputs alternating two-bus and three-bus cases; submit directly to Core."""
    if isinstance(count, bool) or not isinstance(count, int) or count <= 0 or count % 2:
        raise ValueError("count must be a positive even integer")
    pairs = count // 2
    plan = []
    for k in range(pairs):
        load_factor = round(0.5 + 1.0 * (k + 1) / (pairs + 1), 4)
        loads = [
            {"busId": "BUS-A", "pMw": round(0.4 + 0.2 * k, 4), "qMvar": round(0.05 + 0.02 * k, 4)},
            {"busId": "BUS-B", "pMw": round(1.0 + 0.2 * k, 4), "qMvar": round(0.25 + 0.02 * k, 4)},
        ]
        plan.append({"caseId": "two-bus-20kv-v1", "loadFactor": load_factor})
        plan.append({"caseId": "three-bus-20kv-v1", "loads": loads})
    return plan


def _is_success(probe):
    return (probe.get("httpStatus") == 200
            and not probe.get("clientError")
            and not probe.get("timedOut"))


def summarize_window(probes):
    items = list(probes)
    requests = len(items)
    success = 0
    timeouts = 0
    replicas = Counter()
    first_failure = None
    for probe in items:
        if _is_success(probe):
            success += 1
            if probe.get("replica") is not None:
                replicas[str(probe["replica"])] += 1
        else:
            if probe.get("timedOut"):
                timeouts += 1
            if first_failure is None:
                first_failure = copy.deepcopy(probe)
    failures = requests - success - timeouts
    spans = []
    index = 0
    while index < requests:
        if _is_success(items[index]):
            index += 1
            continue
        start = items[index]
        end = index
        while end + 1 < requests and not _is_success(items[end + 1]):
            end += 1
        if end + 1 < requests:
            end_probe = items[end + 1]
        else:
            end_probe = items[end]
        start_t = float(start["t"])
        end_t = float(end_probe["t"])
        spans.append({
            "startT": start_t,
            "endT": end_t,
            "startTs": start.get("ts"),
            "endTs": end_probe.get("ts"),
            "durationSec": round(max(0.0, end_t - start_t), 6),
        })
        index = end + 1
    max_unavailable = max((span["durationSec"] for span in spans), default=0.0)
    return {
        "requests": requests,
        "success": success,
        "failures": failures,
        "timeouts": timeouts,
        "successRate": (success / requests) if requests else 0.0,
        "startedAtT": float(items[0]["t"]) if requests else None,
        "endedAtT": float(items[-1]["t"]) if requests else None,
        "startedAt": items[0].get("ts") if requests else None,
        "endedAt": items[-1].get("ts") if requests else None,
        "maxContinuousUnavailableSec": float(max_unavailable),
        "unavailableSpans": spans,
        "firstFailure": first_failure,
        "replicasServed": dict(replicas),
    }


def _number(value):
    if isinstance(value, bool) or value is None:
        return value
    if isinstance(value, (int, float)):
        return float(value)
    try:
        return float(value)
    except (TypeError, ValueError):
        return value


def _norm_loads(loads):
    result = []
    for item in loads or []:
        if not isinstance(item, dict):
            return None
        result.append((str(item.get("busId")), _number(item.get("pMw")), _number(item.get("qMvar"))))
    return tuple(result)


def _input_key(request):
    if not isinstance(request, dict):
        return ("invalid",)
    case_id = request.get("caseId")
    if "loads" in request and request.get("loads") is not None:
        loads = _norm_loads(request.get("loads"))
        if loads is None:
            return ("invalid",)
        return (str(case_id), "loads", loads)
    if "loadFactor" in request:
        return (str(case_id), "loadFactor", _number(request.get("loadFactor")))
    return ("other", json.dumps(request, sort_keys=True, ensure_ascii=False, default=str))


def _row_key(row):
    return _input_key(row)


def _input_label(request):
    if isinstance(request, dict) and isinstance(request.get("loads"), list):
        return {"caseId": request.get("caseId"), "loads": request.get("loads")}
    if isinstance(request, dict) and "loadFactor" in request:
        return {"caseId": request.get("caseId"), "loadFactor": request.get("loadFactor")}
    return request


def _consistent_status(probe, row):
    if _is_success(probe):
        return row.get("status") == "SUCCESS"
    status = row.get("status")
    if status == "SUCCESS":
        return False
    code = probe.get("errorCode")
    if code is None:
        return True
    return status == code or row.get("errorCode") == code


def reconcile_history(probes, rows, *, total_before=None, total_after=None):
    probes = list(probes)
    rows = list(rows)
    probe_keys = [_input_key(probe.get("request")) for probe in probes]
    row_keys = [_row_key(row) for row in rows]
    probe_count = Counter(probe_keys)
    row_count = Counter(row_keys)
    duplicates = []
    missing = []
    extra = []
    mismatches = []
    matched = 0

    for key, count in probe_count.items():
        if count > 1:
            duplicates.append({"kind": "probe_input", "input": _input_label(probes[probe_keys.index(key)].get("request")), "count": count})
    for key, count in row_count.items():
        if count > 1:
            duplicates.append({"kind": "history_input", "input": _input_label(rows[row_keys.index(key)]), "count": count})
    for kind, source, field in (("probe_run_id", probes, "runId"), ("history_run_id", rows, "runId")):
        # A failed Core response carries no runId; the collector fills it from the
        # unique history row matched by input before reconciling.
        counts = Counter(str(item.get(field)) for item in source if item.get(field) is not None)
        for run_id, count in counts.items():
            if count > 1:
                duplicates.append({"kind": kind, "runId": run_id, "count": count})

    probe_index = {key: probes[index] for index, key in enumerate(probe_keys) if probe_count[key] == 1}
    row_index = {key: rows[index] for index, key in enumerate(row_keys) if row_count[key] == 1}
    all_keys = set(probe_count) | set(row_count)
    for key in all_keys:
        p_count = probe_count.get(key, 0)
        r_count = row_count.get(key, 0)
        if p_count == 1 and r_count == 1:
            probe = probe_index[key]
            row = row_index[key]
            reason = None
            if probe.get("runId") is not None and str(probe.get("runId")) != str(row.get("runId")):
                reason = "runId differs"
            elif not _consistent_status(probe, row):
                reason = "status differs"
            if reason:
                mismatches.append({"input": _input_label(probe.get("request")),
                                   "probeRunId": probe.get("runId"), "historyRunId": row.get("runId"),
                                   "reason": reason})
            else:
                matched += 1
        elif p_count >= 1 and r_count == 0:
            for probe in (p for p in probes if _input_key(p.get("request")) == key):
                missing.append({"input": _input_label(probe.get("request")), "probeRunId": probe.get("runId")})
        elif p_count == 0 and r_count >= 1:
            for row in (r for r in rows if _row_key(r) == key):
                extra.append({"input": _input_label(row), "historyRunId": row.get("runId")})

    delta = None
    if total_before is not None and total_after is not None:
        delta = int(total_after) - int(total_before)
    ok = (not missing and not extra and not duplicates and not mismatches
          and matched == len(probes) == len(rows))
    if delta is not None and delta != len(probes):
        ok = False
    return {
        "requests": len(probes),
        "historyRows": len(rows),
        "matched": matched,
        "missing": missing,
        "extra": extra,
        "duplicates": duplicates,
        "mismatches": mismatches,
        "delta": delta,
        "ok": bool(ok),
    }


def _ts_key(value):
    text = str(value)
    try:
        return dt.datetime.fromisoformat(text.replace("Z", "+00:00")).timestamp()
    except (ValueError, TypeError):
        return None


def select_access_records(lines, client_ip, *, since=None, until=None):
    since_key = _ts_key(since) if since is not None else None
    until_key = _ts_key(until) if until is not None else None
    selected = {}
    for line in lines:
        if isinstance(line, (bytes, bytearray)):
            try:
                line = line.decode("utf-8")
            except UnicodeDecodeError:
                continue
        if not isinstance(line, str):
            continue
        text = line.strip()
        if not text:
            continue
        try:
            record = json.loads(text)
        except (ValueError, TypeError):
            continue
        if not isinstance(record, dict):
            continue
        if record.get("schema") != ACCESS_SCHEMA:
            continue
        if record.get("client") != client_ip or record.get("path") != "/simulate":
            continue
        ts = record.get("ts")
        key = _ts_key(ts)
        if since_key is not None:
            if key is None or key < since_key:
                continue
        if until_key is not None:
            if key is None or key > until_key:
                continue
        seq = record.get("seq")
        if isinstance(seq, bool) or not isinstance(seq, int):
            continue
        if seq in selected:
            continue
        selected[seq] = {field: copy.deepcopy(record[field])
                         for field in ACCESS_FIELDS if field in record}
    return [selected[seq] for seq in sorted(selected)]


def attach_replicas(probes, records):
    records = list(records)
    unique = defaultdict(list)
    for record in records:
        if record.get("outcome") != "success":
            continue
        if record.get("request") is None or record.get("upstream") is None:
            continue
        unique[_input_key(record.get("request"))].append(str(record["upstream"]))
    for probe in probes:
        if not _is_success(probe):
            probe["replica"] = None
            continue
        candidates = unique.get(_input_key(probe.get("request")), [])
        probe["replica"] = candidates[0] if len(candidates) == 1 else None
    return probes


def _history_valid(window):
    history = window.get("history")
    if not isinstance(history, dict) or history.get("ok") is not True:
        return False
    delta = history.get("delta")
    if delta is not None and delta != window.get("requests"):
        return False
    return True


def evaluate_scenario(scenario, thresholds=None):
    limits = dict(DEFAULT_THRESHOLDS)
    if thresholds:
        limits.update(thresholds)
    failures = []

    def fail(code, message):
        failures.append({"code": code, "message": message})

    windows = scenario.get("windows") or {}
    normal = windows.get("normal") or {}
    fault = windows.get("fault") or {}
    recovery = windows.get("recovery") or {}
    target = scenario.get("target")
    survivor = scenario.get("survivor")
    target = str(target) if target is not None else ""
    survivor = str(survivor) if survivor is not None else ""

    normal_rate = normal.get("successRate")
    if not isinstance(normal_rate, (int, float)) or normal_rate < limits["normal_success_rate"]:
        fail("NORMAL_SUCCESS_RATE", "normal success rate below threshold")
    normal_requests = normal.get("requests", 0) or 0
    normal_replicas = normal.get("replicasServed") or {}
    need = limits["normal_min_success_per_replica"]
    if normal_requests < limits["normal_min_requests"] or any(
            int(normal_replicas.get(name, 0)) < need for name in (target, survivor)):
        fail("NORMAL_REPLICA_COVERAGE", "normal window did not serve both replicas sufficiently")
    if not _history_valid(normal):
        fail("NORMAL_HISTORY", "normal window history reconciliation failed")

    fault_rate = fault.get("successRate")
    if not isinstance(fault_rate, (int, float)) or fault_rate < limits["fault_min_success_rate"]:
        fail("FAULT_SUCCESS_RATE", "fault success rate below threshold")
    if float(fault.get("maxContinuousUnavailableSec", 0.0)) > limits["fault_max_unavailable_sec"]:
        fail("FAULT_UNAVAILABLE", "fault continuous unavailability above threshold")
    fault_replicas = fault.get("replicasServed") or {}
    if int(fault_replicas.get(target, 0)) != 0:
        fail("FAULT_TARGET_SERVED", "stopped target replica served a successful request")
    first_failure = fault.get("firstFailure")
    if isinstance(first_failure, dict):
        started = fault.get("startedAtT")
        try:
            delay = float(first_failure.get("t")) - float(started)
        except (TypeError, ValueError):
            delay = None
        if delay is not None and delay > limits["fault_max_first_failure_sec"]:
            fail("FAULT_FIRST_FAILURE_LATE", "first fault failure did not occur promptly")
    if not _history_valid(fault):
        fail("FAULT_HISTORY", "fault window history reconciliation failed")

    recovery_rate = recovery.get("successRate")
    if not isinstance(recovery_rate, (int, float)) or recovery_rate < limits["recovery_success_rate"]:
        fail("RECOVERY_SUCCESS_RATE", "recovery success rate below threshold")
    recovery_replicas = recovery.get("replicasServed") or {}
    if int(recovery_replicas.get(target, 0)) < limits["recovery_min_recovered_success"]:
        fail("RECOVERY_REPLICA_COVERAGE", "recovered replica did not rejoin the traffic")
    timing = scenario.get("recovery") or {}
    first_success = timing.get("secToFirstSuccess")
    if not isinstance(first_success, (int, float)) or first_success > limits["recovery_max_sec_to_first_success"]:
        fail("RECOVERY_FIRST_SUCCESS", "time to first success after restart above threshold")
    rejoin = timing.get("secToRejoin")
    if not isinstance(rejoin, (int, float)) or rejoin > limits["recovery_max_sec_to_rejoin"]:
        fail("RECOVERY_REJOIN", "time to rejoin after restart above threshold")
    if not _history_valid(recovery):
        fail("RECOVERY_HISTORY", "recovery window history reconciliation failed")

    if scenario.get("isolationUnchanged") is not True:
        fail("ISOLATION_CHANGED", "deploy/sconnect isolation snapshot changed")
    return failures
