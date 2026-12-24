"""HA-01 internal proxy: stdlib only, listens on 8080, no host port.

Round-robins POST /simulate between two simulation replicas, tracks health via
GET /health, retries at most once only when no upstream response was received,
and writes one JSON access record per client request to stdout.
"""
from __future__ import annotations

import http.client
import json
import os
import socket
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ha01lib  # noqa: E402

PROBE_INTERVAL = 0.5
PROBE_CONNECT_TIMEOUT = 0.5
PROBE_REQUEST_TIMEOUT = 1.0
CONNECT_TIMEOUT = 0.5
REQUEST_TIMEOUT = 2.5
OVERALL_BUDGET = 4.5
MAX_BODY = 4 * 1024 * 1024


def parse_upstreams(text):
    result = []
    for chunk in (text or "").split(","):
        chunk = chunk.strip()
        if not chunk:
            continue
        if "://" in chunk:
            chunk = urlsplit(chunk).netloc or chunk
        host, _, port = chunk.rpartition(":")
        if not host or not port.isdigit():
            raise ValueError("HA01_UPSTREAMS entries must be host:port")
        result.append((host, int(port)))
    return result or [("simulation-1", 8080), ("simulation-2", 8080)]


class Upstream:
    def __init__(self, host, port):
        self.name = host
        self.host = host
        self.port = int(port)


def _probe(upstream):
    conn = http.client.HTTPConnection(upstream.host, upstream.port, timeout=PROBE_CONNECT_TIMEOUT)
    try:
        conn.connect()
        conn.sock.settimeout(PROBE_REQUEST_TIMEOUT)
        conn.request("GET", "/health", headers={"Accept": "application/json", "Connection": "close"})
        response = conn.getresponse()
        body = response.read(65536)
        if response.status != 200:
            return False
        try:
            payload = json.loads(body.decode("utf-8", "replace"))
        except ValueError:
            return False
        return isinstance(payload, dict) and payload.get("status") == "ok"
    except (OSError, http.client.HTTPException, socket.timeout):
        return False
    finally:
        conn.close()


def _health_loop(router, upstream):
    while True:
        try:
            router.report(upstream.name, _probe(upstream))
        except Exception:  # never let a probe kill the loop
            router.report(upstream.name, False)
        time.sleep(PROBE_INTERVAL)


class _ForwardError(Exception):
    def __init__(self, timed_out):
        super().__init__("timeout" if timed_out else "upstream error")
        self.timed_out = timed_out


def _forward(upstream, method, path, body, content_type, accept, timeout):
    conn = http.client.HTTPConnection(upstream.host, upstream.port, timeout=CONNECT_TIMEOUT)
    try:
        try:
            conn.connect()
        except socket.timeout:
            raise _ForwardError(True)
        except OSError:
            raise _ForwardError(False)
        try:
            conn.sock.settimeout(max(0.05, timeout))
        except OSError:
            raise _ForwardError(False)
        headers = {"Connection": "close", "Accept": accept or "*/*"}
        if content_type:
            headers["Content-Type"] = content_type
        try:
            conn.request(method, path, body=body if body else None, headers=headers)
            response = conn.getresponse()
            payload = response.read(MAX_BODY)
        except socket.timeout:
            raise _ForwardError(True)
        except (OSError, http.client.HTTPException):
            raise _ForwardError(False)
        return response.status, response.getheader("Content-Type") or "application/json", payload
    finally:
        conn.close()


def _error_code(payload):
    try:
        data = json.loads(payload.decode("utf-8", "replace"))
        if isinstance(data, dict) and isinstance(data.get("error"), dict):
            code = data["error"].get("code")
            if isinstance(code, str) and code:
                return code
    except ValueError:
        pass
    return None


def _error_body(code, message):
    return json.dumps({"error": {"code": code, "message": message}}, ensure_ascii=False).encode("utf-8")


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    router = None
    upstreams = {}
    seq_lock = threading.Lock()
    seq = 0

    def log_message(self, fmt, *args):  # keep stdout reserved for access records
        pass

    def _next_seq(self):
        with Handler.seq_lock:
            Handler.seq += 1
            return Handler.seq

    def _read_body(self):
        try:
            length = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            length = 0
        if length < 0 or length > MAX_BODY:
            return None
        return self.rfile.read(length) if length else b""

    def _send(self, status, body, content_type="application/json"):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Connection", "close")
        self.end_headers()
        try:
            self.wfile.write(body)
        except OSError:
            pass

    def _handle(self):
        started = time.perf_counter()
        client = self.client_address[0]
        method = self.command
        split = urlsplit(self.path)
        log_path = split.path
        body = self._read_body()
        if body is None:
            self._send(413, _error_body("PAYLOAD_TOO_LARGE", "request body too large"))
            return
        request_obj = None
        if log_path == "/simulate" and body:
            try:
                parsed = json.loads(body.decode("utf-8"))
                if isinstance(parsed, dict):
                    request_obj = parsed
            except (ValueError, UnicodeDecodeError):
                request_obj = None

        router = Handler.router
        upstream = None
        attempted = []
        status = None
        outcome = None
        error_code = None
        response = None
        deadline = started + OVERALL_BUDGET
        timed_out = False
        try:
            candidate_name = router.next_upstream()
            upstream = Handler.upstreams.get(candidate_name) if candidate_name else None
            if upstream is None:
                status = 503
                outcome = "no_healthy_upstream"
                error_code = ha01lib.SIMULATION_UNAVAILABLE
            else:
                while True:
                    attempted.append(upstream.name)
                    remaining = min(REQUEST_TIMEOUT, deadline - time.perf_counter())
                    if remaining <= 0.05:
                        timed_out = True
                        raise _ForwardError(True)
                    try:
                        response = _forward(upstream, method, self.path, body,
                                            self.headers.get("Content-Type"), self.headers.get("Accept"),
                                            remaining)
                    except _ForwardError as exc:
                        router.report(upstream.name, False)
                        timed_out = exc.timed_out
                        if len(attempted) >= 2:
                            break
                        candidate_name = router.next_upstream()
                        if candidate_name is None or candidate_name in attempted:
                            break
                        upstream = Handler.upstreams.get(candidate_name)
                        if upstream is None:
                            break
                        continue
                    router.report(upstream.name, True)
                    break
                if response is not None:
                    status, content_type, payload = response
                    outcome = "success" if 200 <= status < 400 else "upstream_error"
                    if outcome == "upstream_error":
                        error_code = _error_code(payload) or ("UPSTREAM_HTTP_%d" % status)
                    else:
                        error_code = None
                    self._send(status, payload, content_type)
                elif timed_out:
                    status = 504
                    outcome = "timeout"
                    error_code = ha01lib.SIMULATION_TIMEOUT
                    self._send(504, _error_body(error_code, "simulation upstream timed out"))
                else:
                    status = 503
                    outcome = "no_healthy_upstream"
                    error_code = ha01lib.SIMULATION_UNAVAILABLE
                    upstream = None
                    self._send(503, _error_body(error_code, "no healthy simulation replica"))
        except Exception:
            if response is None and status is None:
                status = 503
                outcome = "no_healthy_upstream"
                error_code = ha01lib.SIMULATION_UNAVAILABLE
                upstream = None
                self._send(503, _error_body(error_code, "simulation proxy error"))
        finally:
            if outcome in ("success", "upstream_error") and upstream is not None:
                logged_upstream = upstream.name
            elif outcome == "timeout" and attempted:
                logged_upstream = attempted[-1]
            else:
                logged_upstream = None
            record = {
                "schema": ha01lib.ACCESS_SCHEMA,
                "ts": ha01lib.utc_now(),
                "seq": self._next_seq(),
                "client": client,
                "method": method,
                "path": log_path,
                "upstream": logged_upstream,
                "status": status,
                "outcome": outcome,
                "errorCode": error_code,
                "durationMs": round((time.perf_counter() - started) * 1000.0, 1),
                "request": request_obj,
            }
            sys.stdout.write(json.dumps(record, ensure_ascii=False, separators=(",", ":")) + "\n")
            sys.stdout.flush()

    do_GET = _handle
    do_POST = _handle
    do_PUT = _handle
    do_PATCH = _handle
    do_DELETE = _handle
    do_HEAD = _handle
    do_OPTIONS = _handle


def main():
    port = int(os.environ.get("HA01_PORT", "8080"))
    upstreams = [Upstream(host, port_) for host, port_ in parse_upstreams(os.environ.get("HA01_UPSTREAMS"))]
    router = ha01lib.HealthRouter([item.name for item in upstreams],
                                  probe_interval=PROBE_INTERVAL,
                                  failure_threshold=1, success_threshold=1)
    Handler.router = router
    Handler.upstreams = {item.name: item for item in upstreams}
    for item in upstreams:
        threading.Thread(target=_health_loop, args=(router, item), daemon=True,
                         name="health-" + item.name).start()
    server = ThreadingHTTPServer(("0.0.0.0", port), Handler)
    server.daemon_threads = True
    print("ha01 proxy listening on %d upstreams=%s" % (port, ",".join(u.name for u in upstreams)),
          file=sys.stderr, flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
