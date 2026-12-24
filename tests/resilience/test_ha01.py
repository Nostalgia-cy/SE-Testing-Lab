"""HA-01 红阶段离线测试：Compose 静态契约（3.2）与纯逻辑 API（3.4）。

边界：不启动 Docker、不发真实请求、不读取 .local 内容、不修改实现。
实现模块位于 deploy/ha01/ha01lib.py；缺失时各逻辑用例以清晰原因失败。
"""
import copy
import json
import sys
import unittest
from collections.abc import Mapping
from pathlib import Path

import yaml

HERE = Path(__file__).resolve()


def _find_repo_root():
    """在仓库 tests/resilience/ 下运行时取仓库根；在会话工作区运行时回退到实际仓库。"""
    for parent in HERE.parents:
        if (parent / "deploy").is_dir() and (parent / "tests").is_dir() and (parent / "app").is_dir():
            return parent
    return Path(r"E:\project\课程\软测\SE-Testing-Lab")


REPO_ROOT = _find_repo_root()
HA01_DIR = REPO_ROOT / "deploy" / "ha01"
COMPOSE_FILE = HA01_DIR / "compose.ha01.yml"
if str(HA01_DIR) not in sys.path:
    sys.path.insert(0, str(HA01_DIR))

try:
    import ha01lib
    IMPORT_ERROR = None
except Exception as exc:  # pragma: no cover - 红阶段实现缺失属预期
    ha01lib = None
    IMPORT_ERROR = exc

ACCESS_FIELDS = {
    "schema", "ts", "seq", "client", "method", "path", "upstream",
    "status", "outcome", "errorCode", "durationMs", "request",
}
FAULT_CODE = "SIMULATION_UNAVAILABLE"
SIMULATION_IMAGE_PREFIX = "se-testing-lab/simulation:"
BUILDER_IMAGE = "se-testing-lab/builder:jdk25-node22"


# --------------------------------------------------------------------------
# 通用辅助
# --------------------------------------------------------------------------
def _count(value):
    """契约只冻结字段名，不冻结 matched/missing 等为计数还是列表。"""
    if isinstance(value, bool):
        raise AssertionError("该字段不应为布尔值: %r" % (value,))
    if isinstance(value, (int, float)):
        return int(value)
    if isinstance(value, Mapping):
        return len(value)
    if isinstance(value, (list, tuple, set, frozenset)):
        return len(value)
    raise AssertionError("无法计数的返回值: %r" % (value,))


def _codes_from(case, scenario, **kwargs):
    failures = case.lib.evaluate_scenario(scenario, **kwargs)
    case.assertIsInstance(failures, list, "evaluate_scenario 应返回失败项列表")
    codes = []
    for item in failures:
        case.assertIsInstance(item, Mapping, "失败项应为 {code, message}: %r" % (item,))
        case.assertIn("code", item)
        case.assertIn("message", item)
        case.assertTrue(str(item["message"]).strip(), "失败项 message 不应为空")
        codes.append(item["code"])
    return codes


def _history_row(probe):
    """按 Core history 列表项形状构造一行：runId/caseId/loadFactor|loads/status/errorCode。"""
    request = probe["request"]
    ok = (
        probe.get("httpStatus") == 200
        and not probe.get("clientError")
        and not probe.get("timedOut")
    )
    row = {
        "runId": probe["runId"],
        "caseId": request["caseId"],
        "createdAt": "2026-12-23T10:00:00.000Z",
        "status": "SUCCESS" if ok else (probe.get("errorCode") or "FAILED"),
    }
    if "loadFactor" in request:
        row["loadFactor"] = request["loadFactor"]
    if "loads" in request:
        row["loads"] = copy.deepcopy(request["loads"])
    if not ok:
        row["errorCode"] = probe.get("errorCode")
    return row


def _make_probe(i, t, *, http_status=200, error_code=None, client_error=None,
                timed_out=False, replica=None, run_id=None, request=None, method="POST"):
    """构造一条最小 probe；未显式给出 request 时按 i 生成窗口内唯一输入。"""
    if request is None:
        request = {"caseId": "two-bus-20kv-v1", "loadFactor": round(0.5 + 0.01 * i, 4)}
    return {
        "t": float(t),
        "ts": "2026-12-23T10:00:%02d.000Z" % (i % 60),
        "request": copy.deepcopy(request),
        "httpStatus": http_status,
        "errorCode": error_code,
        "clientError": client_error,
        "timedOut": bool(timed_out),
        "latencyMs": 1.0,
        "runId": run_id if run_id is not None else "run-%02d" % i,
        "replica": replica,
        "method": method,
    }


def _access_record(seq, *, client="10.0.0.2", path="/simulate",
                   ts="2026-12-23T10:00:01.000Z", schema="ha01-access/v1",
                   outcome="success", upstream="simulation-1", status=200,
                   error_code=None, method="POST", duration_ms=3.5,
                   request=None, extra=None):
    record = {
        "schema": schema, "ts": ts, "seq": seq, "client": client, "method": method,
        "path": path, "upstream": upstream, "status": status, "outcome": outcome,
        "errorCode": error_code, "durationMs": duration_ms,
        "request": copy.deepcopy(request) if request is not None
        else {"caseId": "two-bus-20kv-v1", "loadFactor": 0.5},
    }
    if extra:
        record.update(extra)
    return record


def _replica_counts(summary):
    """归一 replicasServed：接受 {名:次数}、[{replica,count}] 或成功副本名列表。"""
    value = summary.get("replicasServed")
    counts = {}

    def bump(name, n):
        key = str(name)
        counts[key] = counts.get(key, 0) + int(n)

    def numeric_count(mapping):
        for key in ("success", "successes", "count", "served"):
            val = mapping.get(key)
            if isinstance(val, (int, float)) and not isinstance(val, bool):
                return int(val)
        return None

    if isinstance(value, Mapping):
        for key, val in value.items():
            if isinstance(val, bool):
                continue
            if isinstance(val, (int, float)):
                bump(key, val)
            elif isinstance(val, Mapping):
                n = numeric_count(val)
                bump(key, 1 if n is None else n)
            elif isinstance(val, (list, tuple, set)):
                bump(key, len(val))
    elif isinstance(value, (list, tuple)):
        for item in value:
            if isinstance(item, str):
                bump(item, 1)
            elif isinstance(item, Mapping):
                name = item.get("replica") or item.get("name") or item.get("upstream") or item.get("service")
                n = numeric_count(item)
                if name is not None:
                    bump(name, 1 if n is None else n)
    return {key: val for key, val in counts.items() if val > 0}


def _healthy_names(router, candidates):
    value = router.healthy()
    if isinstance(value, Mapping):
        result = set()
        for key, state in value.items():
            if isinstance(state, Mapping):
                flag = state.get("healthy", state.get("ok", True))
                if isinstance(flag, str):
                    flag = flag.lower() in ("healthy", "ok", "up", "true")
                if flag:
                    result.add(str(key))
            elif state:
                result.add(str(key))
        return result & set(candidates)
    if isinstance(value, (list, tuple, set, frozenset)):
        result = set()
        for item in value:
            if isinstance(item, str):
                result.add(item)
            elif isinstance(item, Mapping):
                flag = item.get("healthy", item.get("ok", True))
                if isinstance(flag, str):
                    flag = flag.lower() in ("healthy", "ok", "up", "true")
                if flag:
                    for key in ("upstream", "name", "service", "replica"):
                        if key in item:
                            result.add(str(item[key]))
                            break
        return result & set(candidates)
    if isinstance(value, bool):
        return set(candidates) if value else set()
    raise AssertionError("healthy() 返回值无法识别: %r" % (value,))


# --------------------------------------------------------------------------
# 3.2 Compose 静态契约
# --------------------------------------------------------------------------
def _load_compose(case):
    if not COMPOSE_FILE.is_file():
        case.fail("文件缺失：%s 不存在，无法校验 Compose 静态契约" % COMPOSE_FILE)
    try:
        data = yaml.safe_load(COMPOSE_FILE.read_text(encoding="utf-8"))
    except Exception as exc:  # noqa: BLE001
        case.fail("Compose YAML 无法解析：%s" % exc)
    if not isinstance(data, Mapping):
        case.fail("Compose YAML 顶层应为映射")
    return data


def _service_env(service):
    env = service.get("environment")
    result = {}
    if isinstance(env, Mapping):
        for key, val in env.items():
            result[str(key)] = "" if val is None else val
    elif isinstance(env, (list, tuple)):
        for item in env:
            if isinstance(item, str) and "=" in item:
                key, val = item.split("=", 1)
                result[key] = val
            elif isinstance(item, str):
                result[item] = None
    return result


def _normalize_ports(service):
    ports = service.get("ports") or []
    result = []
    for port in ports:
        if isinstance(port, Mapping):
            result.append({
                "host_ip": str(port.get("host_ip", "") or ""),
                "published": str(port.get("published", "") or ""),
                "target": str(port.get("target", "") or ""),
            })
        else:
            text = str(port).split("/")[0]
            parts = text.split(":")
            if len(parts) == 3:
                host_ip, published, target = parts
            elif len(parts) == 2:
                host_ip, published, target = "", parts[0], parts[1]
            else:
                host_ip, published, target = "", "", parts[0]
            result.append({"host_ip": host_ip, "published": published, "target": target})
    return result


def _named_volumes(compose):
    volumes = compose.get("volumes") or {}
    if not isinstance(volumes, Mapping):
        return {}
    result = {}
    for key, cfg in volumes.items():
        actual = key
        if isinstance(cfg, Mapping) and cfg.get("name"):
            actual = cfg.get("name")
        result[str(key)] = str(actual)
    return result


def _volume_mounts(service):
    for mount in service.get("volumes") or []:
        if isinstance(mount, Mapping):
            read_only = mount.get("read_only", False)
            if isinstance(read_only, str):
                read_only = read_only.lower() == "true"
            yield str(mount.get("source", "") or ""), bool(read_only)
        else:
            parts = str(mount).split(":")
            source = parts[0] if parts else ""
            read_only = len(parts) > 2 and "ro" in parts[2].split(",")
            yield source, bool(read_only)


class ComposeContractTest(unittest.TestCase):
    REQUIRED_SERVICES = ("proxy", "simulation-1", "simulation-2", "core", "postgres", "redis")

    def setUp(self):
        self.compose = _load_compose(self)
        services = self.compose.get("services")
        self.assertIsInstance(services, Mapping, "Compose 顶层 services 必须为映射")
        self.services = services

    def _service(self, name):
        service = self.services.get(name)
        self.assertIsInstance(service, Mapping, "Compose 缺少服务 %r" % name)
        return service

    def test_top_level_project_name_and_services(self):
        self.assertEqual(self.compose.get("name"), "ha01", "顶层 name 必须为 ha01")
        for name in self.REQUIRED_SERVICES:
            self._service(name)

    def test_ports_only_core_published_on_loopback(self):
        core_ports = _normalize_ports(self._service("core"))
        self.assertEqual(len(core_ports), 1, "core 只允许发布一个宿主端口 127.0.0.1:28282:28280")
        binding = core_ports[0]
        self.assertEqual(binding["host_ip"], "127.0.0.1", "core 宿主端口必须只绑定 127.0.0.1")
        self.assertEqual(binding["published"], "28282", "core 宿主端口必须为 28282")
        self.assertEqual(binding["target"], "28280", "core 容器端口必须为 28280")
        for name, service in self.services.items():
            if name == "core" or not isinstance(service, Mapping):
                continue
            self.assertEqual(_normalize_ports(service), [], "服务 %s 不应发布宿主端口" % name)

    def test_images_are_local_and_expected(self):
        sim1 = self._service("simulation-1").get("image")
        sim2 = self._service("simulation-2").get("image")
        self.assertEqual(sim1, sim2, "两副本必须使用同一 simulation 镜像")
        # 契约歧义：requirements 3.2 写 simulation:sprint1，交接说明本机镜像为
        # simulation:sprint3-e8eed90；此处只冻结仓库前缀与两副本一致，标签由 lead 裁定。
        self.assertTrue(str(sim1).startswith(SIMULATION_IMAGE_PREFIX),
                        "两副本镜像应为 se-testing-lab/simulation:<tag>，实际: %r" % (sim1,))
        self.assertEqual(self._service("core").get("image"), BUILDER_IMAGE)
        proxy_image = str(self._service("proxy").get("image") or "")
        allowed_proxy = proxy_image.startswith(SIMULATION_IMAGE_PREFIX) or proxy_image == BUILDER_IMAGE
        self.assertTrue(allowed_proxy,
                        "proxy 必须使用本机已有的 simulation 或 builder 镜像，实际: %r" % (proxy_image,))
        for name, service in self.services.items():
            if not isinstance(service, Mapping):
                continue
            image = str(service.get("image") or "").lower()
            self.assertNotIn("nginx", image, "服务 %s 不得使用 nginx" % name)
            self.assertNotIn("haproxy", image, "服务 %s 不得使用 haproxy" % name)

    def test_networks_are_project_internal_and_core_points_to_proxy(self):
        text = COMPOSE_FILE.read_text(encoding="utf-8").replace("\\", "/")
        self.assertNotIn("sconnect_net", text, "Compose 不得出现 sconnect_net")
        self.assertIn("http://proxy:8080/simulate", text,
                      "Core 应指向 http://proxy:8080/simulate（或等效 Spring 配置）")
        networks = self.compose.get("networks") or {}
        if networks is None:
            networks = {}
        self.assertIsInstance(networks, Mapping, "顶层 networks 应为映射")
        for key, cfg in networks.items():
            cfg = cfg if isinstance(cfg, Mapping) else {}
            self.assertFalse(cfg.get("external"), "网络 %s 不得为 external" % key)
            self.assertNotIn("sconnect_net", str(cfg.get("name", key)))
        for name, service in self.services.items():
            if not isinstance(service, Mapping):
                continue
            used = service.get("networks")
            if isinstance(used, Mapping):
                used = set(used)
            elif isinstance(used, (list, tuple)):
                used = set(str(item) for item in used)
            else:
                used = set()
            for net in used:
                self.assertIn(net, networks, "服务 %s 使用了未声明的网络 %r" % (name, net))

    def test_data_names_and_runtime_credential_reference(self):
        text = COMPOSE_FILE.read_text(encoding="utf-8").replace("\\", "/")
        self.assertIn("../.local/core.env", text,
                      "凭据应仅在运行期从 ../.local/core.env 引用")
        postgres_text = yaml.safe_dump(self._service("postgres"), allow_unicode=True)
        self.assertIn("sconnect_ha01", postgres_text,
                      "项目内 PostgreSQL 应配置库名 sconnect_ha01")
        core_env = _service_env(self._service("core"))
        core_values = " ".join(str(val) for val in core_env.values() if val is not None)
        self.assertIn("sconnect_ha01", core_values,
                      "Core 数据源应指向独立库 sconnect_ha01")
        prefix_ok = False
        for service in self.services.values():
            if not isinstance(service, Mapping):
                continue
            env = _service_env(service)
            if str(env.get("CACHE_KEY_PREFIX")) == "sconnect_ha01:":
                prefix_ok = True
        self.assertTrue(prefix_ok, "应有服务设置 CACHE_KEY_PREFIX=sconnect_ha01:")

    def test_volumes_owned_by_project_and_container_names_scoped(self):
        declared = _named_volumes(self.compose)
        for key, actual in declared.items():
            self.assertTrue(actual.startswith("ha01_"),
                            "命名卷 %s 的实际名 %r 应以 ha01_ 开头" % (key, actual))
        for name, service in self.services.items():
            if not isinstance(service, Mapping):
                continue
            for source, read_only in _volume_mounts(service):
                if not source:
                    continue
                lowered = source.lower()
                self.assertNotIn("sconnect", lowered,
                                 "服务 %s 不得挂载/写入 sconnect 卷: %s" % (name, source))
                if "deploy" in lowered:
                    self.assertIn("backend-source", lowered,
                                  "服务 %s 仅允许只读挂载 deploy_backend-source，实际: %s" % (name, source))
                    self.assertTrue(read_only, "服务 %s 挂载 %s 必须只读" % (name, source))
            container_name = service.get("container_name")
            if container_name:
                lowered = str(container_name).lower()
                self.assertNotIn("sconnect", lowered)
                self.assertNotIn("deploy", lowered)
                self.assertIn("ha01", lowered, "container_name %r 应属于 ha01 项目" % container_name)


# --------------------------------------------------------------------------
# 3.4 纯逻辑 API
# --------------------------------------------------------------------------
class LibTest(unittest.TestCase):
    def setUp(self):
        if ha01lib is None:
            self.fail(
                "功能缺失：无法导入 deploy/ha01/ha01lib.py（%s）。"
                "红阶段预期：纯逻辑 API 尚未实现。" % (IMPORT_ERROR,)
            )
        self.lib = ha01lib


class HealthRouterTest(LibTest):
    def _seen(self, router, n):
        return {router.next_upstream() for _ in range(n)}

    def test_initially_all_healthy_and_round_robin(self):
        router = self.lib.HealthRouter(["simulation-1", "simulation-2"])
        picked = [router.next_upstream() for _ in range(4)]
        self.assertNotIn(None, picked, "初始应全部健康")
        self.assertEqual(set(picked[0:2]), {"simulation-1", "simulation-2"},
                         "健康副本间应轮询")
        self.assertNotEqual(picked[0], picked[1])
        self.assertEqual(picked[0], picked[2], "两副本轮询应交替")
        self.assertEqual(picked[1], picked[3])
        self.assertEqual(_healthy_names(router, ["simulation-1", "simulation-2"]),
                         {"simulation-1", "simulation-2"})
        self.assertIsNotNone(router.snapshot(), "snapshot() 应返回非空状态")

    def test_failure_threshold_and_success_recovery(self):
        router = self.lib.HealthRouter(["a", "b"], failure_threshold=2, success_threshold=2)
        self.assertEqual(self._seen(router, 4), {"a", "b"})
        router.report("a", False)
        self.assertEqual(self._seen(router, 4), {"a", "b"},
                         "连续失败未达阈值前不应转为不健康")
        router.report("a", False)
        self.assertEqual(self._seen(router, 6), {"b"}, "连续失败达阈值应转为不健康")
        self.assertEqual(_healthy_names(router, ["a", "b"]), {"b"})
        router.report("a", True)
        self.assertEqual(self._seen(router, 6), {"b"},
                         "连续成功未达阈值前不应恢复")
        router.report("a", True)
        self.assertEqual(self._seen(router, 6), {"a", "b"}, "连续成功达阈值应恢复健康")

    def test_thresholds_count_consecutive_results(self):
        router = self.lib.HealthRouter(["a", "b"], failure_threshold=2, success_threshold=2)
        router.report("a", False)
        router.report("a", True)
        router.report("a", False)
        self.assertEqual(self._seen(router, 4), {"a", "b"},
                         "失败-成功-失败不构成连续两次失败")
        router.report("a", False)
        self.assertEqual(self._seen(router, 6), {"b"})
        router.report("a", True)
        router.report("a", False)
        router.report("a", True)
        self.assertEqual(self._seen(router, 6), {"b"},
                         "成功-失败-成功不构成连续两次成功")
        router.report("a", True)
        self.assertEqual(self._seen(router, 6), {"a", "b"})

    def test_all_unhealthy_returns_none_until_recovery(self):
        router = self.lib.HealthRouter(["a", "b"])
        self.assertIsNotNone(router.next_upstream())
        router.report("a", False)
        router.report("b", False)
        self.assertIsNone(router.next_upstream(), "无健康副本应返回 None")
        self.assertIsNone(router.next_upstream())
        self.assertEqual(_healthy_names(router, ["a", "b"]), set())
        router.report("b", True)
        self.assertEqual(_healthy_names(router, ["a", "b"]), {"b"})
        self.assertEqual(self._seen(router, 4), {"b"}, "仅健康副本参与轮询")


class BuildProbePlanTest(LibTest):
    def test_default_plan_contract(self):
        raw = self.lib.build_probe_plan()
        self.assertNotIsInstance(raw, (str, bytes, Mapping))
        plan = list(raw)
        self.assertEqual(len(plan), 8)
        load_factors = []
        for index, item in enumerate(plan):
            self.assertIsInstance(item, Mapping)
            if index % 2 == 0:
                self.assertEqual(set(item), {"caseId", "loadFactor"},
                                 "偶数下标应仅含 caseId 与 loadFactor")
                self.assertEqual(item["caseId"], "two-bus-20kv-v1")
                value = item["loadFactor"]
                self.assertIsInstance(value, (int, float))
                self.assertNotIsInstance(value, bool)
                self.assertGreaterEqual(value, 0.5)
                self.assertLessEqual(value, 1.5)
                load_factors.append(float(value))
            else:
                self.assertEqual(set(item), {"caseId", "loads"},
                                 "奇数下标应仅含 caseId 与 loads")
                self.assertEqual(item["caseId"], "three-bus-20kv-v1")
                loads = item["loads"]
                self.assertIsInstance(loads, list)
                self.assertEqual(len(loads), 2)
                bus_ids = []
                numbers = []
                for load in loads:
                    self.assertIsInstance(load, Mapping)
                    self.assertEqual(set(load), {"busId", "pMw", "qMvar"})
                    bus_ids.append(load["busId"])
                    for key in ("pMw", "qMvar"):
                        value = load[key]
                        self.assertIsInstance(value, (int, float))
                        self.assertNotIsInstance(value, bool)
                        if key == "pMw":
                            self.assertGreaterEqual(value, 0.0)
                            self.assertLessEqual(value, 2.0)
                        else:
                            self.assertGreaterEqual(value, 0.0)
                            self.assertLessEqual(value, 0.6)
                        numbers.append(float(value))
                self.assertEqual(sorted(bus_ids), ["BUS-A", "BUS-B"])
                self.assertEqual(len(set(numbers)), 4, "两条负荷的数值应互异")
        self.assertEqual(len(set(load_factors)), len(load_factors),
                         "偶数下标的 loadFactor 应互异")
        canonical = {json.dumps(item, sort_keys=True, ensure_ascii=False) for item in plan}
        self.assertEqual(len(canonical), 8, "整个计划的输入应唯一")

    def test_custom_even_count(self):
        plan = list(self.lib.build_probe_plan(6))
        self.assertEqual(len(plan), 6)
        self.assertEqual([item["caseId"] for item in plan[0:2]],
                         ["two-bus-20kv-v1", "three-bus-20kv-v1"])
        self.assertEqual([item["caseId"] for item in plan[4:6]],
                         ["two-bus-20kv-v1", "three-bus-20kv-v1"])


class SummarizeWindowTest(LibTest):
    def test_mixed_window_counts_spans_and_first_failure(self):
        probes = [
            _make_probe(0, 0.0, replica="simulation-1"),
            _make_probe(1, 1.0, http_status=503, error_code=FAULT_CODE),
            _make_probe(2, 2.0, http_status=503, error_code=FAULT_CODE),
            _make_probe(3, 3.0, replica="simulation-2"),
            _make_probe(4, 4.0, http_status=None, error_code="SIMULATION_TIMEOUT",
                        timed_out=True),
            _make_probe(5, 5.0, replica="simulation-1"),
            _make_probe(6, 6.0, replica="simulation-2"),
            _make_probe(7, 7.0, http_status=503, error_code=FAULT_CODE),
            _make_probe(8, 8.0, http_status=503, error_code=FAULT_CODE),
        ]
        summary = self.lib.summarize_window(probes)
        self.assertEqual(summary["requests"], 9)
        self.assertEqual(summary["success"], 4)
        self.assertEqual(summary["failures"], 4,
                         "failures 应只统计非超时失败")
        self.assertEqual(summary["timeouts"], 1)
        self.assertEqual(summary["requests"],
                         summary["success"] + summary["failures"] + summary["timeouts"])
        self.assertAlmostEqual(summary["successRate"], 4 / 9, delta=1e-9)
        self.assertAlmostEqual(summary["startedAtT"], 0.0, delta=1e-9)
        self.assertAlmostEqual(summary["endedAtT"], 8.0, delta=1e-9)
        self.assertAlmostEqual(summary["maxContinuousUnavailableSec"], 2.0, delta=1e-6,
                               msg="首个失败 t=1 到其后首个成功 t=3 应为 2s")
        self.assertIsInstance(summary["unavailableSpans"], list)
        self.assertEqual(len(summary["unavailableSpans"]), 3,
                         "应有 3 段不可用区间（t1->t3、t4->t5、t7->尾部t8）")
        first = summary["firstFailure"]
        self.assertIsInstance(first, Mapping, "firstFailure 应为首个失败 probe 原文")
        self.assertEqual(first["runId"], probes[1]["runId"])
        self.assertEqual(first["httpStatus"], 503)
        self.assertEqual(first["request"], probes[1]["request"])
        self.assertEqual(_replica_counts(summary),
                         {"simulation-1": 2, "simulation-2": 2})

    def test_http_200_with_transport_error_is_not_success(self):
        probes = [
            _make_probe(0, 0.0, replica="simulation-1"),
            _make_probe(1, 1.0, http_status=200, client_error="ConnectionResetError"),
            _make_probe(2, 2.0, replica="simulation-2"),
        ]
        summary = self.lib.summarize_window(probes)
        self.assertEqual(summary["success"], 2)
        self.assertEqual(summary["failures"], 1)
        self.assertEqual(summary["timeouts"], 0)
        self.assertEqual(summary["requests"], 3)
        self.assertAlmostEqual(summary["maxContinuousUnavailableSec"], 1.0, delta=1e-6)
        self.assertEqual(summary["firstFailure"]["runId"], probes[1]["runId"])

    def test_all_success_window_has_no_failure(self):
        probes = [_make_probe(i, float(i), replica="simulation-1") for i in range(4)]
        summary = self.lib.summarize_window(probes)
        self.assertEqual(summary["success"], 4)
        self.assertEqual(summary["failures"], 0)
        self.assertEqual(summary["timeouts"], 0)
        self.assertAlmostEqual(summary["successRate"], 1.0, delta=1e-9)
        self.assertIsNone(summary["firstFailure"], "无失败时 firstFailure 应为 None")
        self.assertEqual(summary["maxContinuousUnavailableSec"], 0)
        self.assertEqual(list(summary["unavailableSpans"]), [])


class ReconcileHistoryTest(LibTest):
    def _mixed_probes(self):
        return [
            _make_probe(0, 0.0, replica="simulation-1",
                        request={"caseId": "two-bus-20kv-v1", "loadFactor": 0.75}),
            _make_probe(1, 1.0, replica="simulation-2",
                        request={"caseId": "three-bus-20kv-v1", "loads": [
                            {"busId": "BUS-A", "pMw": 1.2, "qMvar": 0.3},
                            {"busId": "BUS-B", "pMw": 0.8, "qMvar": 0.45}]}),
            _make_probe(2, 2.0, http_status=503, error_code=FAULT_CODE,
                        request={"caseId": "two-bus-20kv-v1", "loadFactor": 1.25}),
            _make_probe(3, 3.0, http_status=503, error_code=FAULT_CODE,
                        request={"caseId": "three-bus-20kv-v1", "loads": [
                            {"busId": "BUS-A", "pMw": 0.7, "qMvar": 0.2},
                            {"busId": "BUS-B", "pMw": 1.1, "qMvar": 0.5}]}),
        ]

    def _rows(self, probes):
        return [_history_row(probe) for probe in probes]

    def test_clean_match_with_shuffled_rows_and_totals(self):
        probes = self._mixed_probes()
        rows = self._rows(probes)
        shuffled = [rows[2], rows[0], rows[3], rows[1]]
        result = self.lib.reconcile_history(probes, shuffled, total_before=10, total_after=14)
        self.assertEqual(result["requests"], 4)
        self.assertEqual(_count(result["historyRows"]), 4)
        self.assertEqual(_count(result["matched"]), 4)
        for key in ("missing", "extra", "duplicates", "mismatches"):
            self.assertEqual(_count(result[key]), 0, "%s 应为空" % key)
        self.assertEqual(result["delta"], 4)
        self.assertIs(result["ok"], True)
        without_totals = self.lib.reconcile_history(probes, shuffled)
        self.assertIs(without_totals["ok"], True,
                      "未提供总数时不应因 delta 判定失败")

    def test_numeric_equality_accepts_int_and_float(self):
        probes = [_make_probe(0, 0.0, replica="simulation-1",
                              request={"caseId": "two-bus-20kv-v1", "loadFactor": 1})]
        rows = [{"runId": "run-00", "caseId": "two-bus-20kv-v1", "loadFactor": 1.0,
                 "createdAt": "2026-12-23T10:00:00.000Z", "status": "SUCCESS"}]
        result = self.lib.reconcile_history(probes, rows)
        self.assertIs(result["ok"], True, "loadFactor 1 与 1.0 应数值相等")
        probes = [_make_probe(0, 0.0, replica="simulation-1",
                              request={"caseId": "three-bus-20kv-v1", "loads": [
                                  {"busId": "BUS-A", "pMw": 1, "qMvar": 0},
                                  {"busId": "BUS-B", "pMw": 2, "qMvar": 0}]})]
        rows = [{"runId": "run-00", "caseId": "three-bus-20kv-v1",
                 "loads": [{"busId": "BUS-A", "pMw": 1.0, "qMvar": 0.0},
                           {"busId": "BUS-B", "pMw": 2.0, "qMvar": 0.0}],
                 "createdAt": "2026-12-23T10:00:00.000Z", "status": "SUCCESS"}]
        result = self.lib.reconcile_history(probes, rows)
        self.assertIs(result["ok"], True, "loads 数值应数值相等")

    def test_missing_and_extra_rows(self):
        probes = self._mixed_probes()
        rows = self._rows(probes)
        missing = self.lib.reconcile_history(probes, rows[1:])
        self.assertEqual(_count(missing["missing"]), 1)
        self.assertEqual(_count(missing["matched"]), 3)
        self.assertEqual(_count(missing["historyRows"]), 3)
        self.assertEqual(missing["requests"], 4)
        self.assertIs(missing["ok"], False)

        extra_row = {"runId": "run-extra", "caseId": "two-bus-20kv-v1",
                     "loadFactor": 0.6, "createdAt": "2026-12-23T10:00:00.000Z",
                     "status": "SUCCESS"}
        extra = self.lib.reconcile_history(probes, rows + [extra_row])
        self.assertEqual(_count(extra["extra"]), 1)
        self.assertEqual(_count(extra["matched"]), 4)
        self.assertEqual(_count(extra["historyRows"]), 5)
        self.assertIs(extra["ok"], False)

    def test_duplicate_rows_and_duplicate_run_id(self):
        probes = self._mixed_probes()
        rows = self._rows(probes)
        dup = self.lib.reconcile_history(probes, rows + [copy.deepcopy(rows[0])])
        self.assertIs(dup["ok"], False, "重复行不得通过")
        self.assertGreaterEqual(_count(dup["duplicates"]), 1)

        bad_run = copy.deepcopy(rows[0])
        bad_run["loadFactor"] = 0.6
        dup_run = self.lib.reconcile_history(probes, rows + [bad_run])
        self.assertIs(dup_run["ok"], False, "重复 runId 不得通过")
        self.assertGreaterEqual(
            _count(dup_run["duplicates"]) + _count(dup_run["mismatches"])
            + _count(dup_run["extra"]), 1)

    def test_duplicate_input_probes_are_rejected(self):
        probes = self._mixed_probes()
        extra_probe = _make_probe(4, 4.0, replica="simulation-1",
                                  request=copy.deepcopy(probes[0]["request"]))
        rows = self._rows(probes + [extra_probe])
        result = self.lib.reconcile_history(probes + [extra_probe], rows)
        self.assertIs(result["ok"], False, "重复输入不得通过")
        self.assertGreaterEqual(
            _count(result["duplicates"]) + _count(result["mismatches"])
            + _count(result["extra"]), 1)

    def test_status_mismatch_detected(self):
        probes = self._mixed_probes()
        rows = self._rows(probes)
        rows[0]["status"] = "NOT_CONVERGED"
        rows[0]["errorCode"] = "NOT_CONVERGED"
        result = self.lib.reconcile_history(probes, rows)
        self.assertIs(result["ok"], False)
        self.assertGreaterEqual(_count(result["mismatches"]), 1,
                                "同一输入但状态不一致应计入 mismatches")

    def test_three_bus_load_order_must_match(self):
        probes = self._mixed_probes()
        rows = self._rows(probes)
        rows[1]["loads"] = list(reversed(rows[1]["loads"]))
        result = self.lib.reconcile_history(probes, rows)
        self.assertIs(result["ok"], False, "三节点 loads 顺序不同不应匹配")
        self.assertGreaterEqual(
            _count(result["missing"]) + _count(result["mismatches"]), 1)

    def test_total_delta_must_equal_requests(self):
        probes = self._mixed_probes()
        rows = self._rows(probes)
        result = self.lib.reconcile_history(probes, rows, total_before=10, total_after=13)
        self.assertEqual(result["delta"], 3)
        self.assertIs(result["ok"], False, "total_after-total_before 应与 requests 相等")


class SelectAccessRecordsTest(LibTest):
    def _lines(self):
        records = [
            _access_record(5, ts="2026-12-23T10:00:03.000Z", upstream="simulation-2",
                           extra={"headers": {"Authorization": "Bearer secret"},
                                  "authorization": "Bearer secret", "cookie": "sid=1"}),
            _access_record(2, ts="2026-12-23T10:00:01.000Z", upstream="simulation-1"),
            _access_record(5, ts="2026-12-23T10:00:03.000Z", upstream="simulation-2"),
            _access_record(3, client="10.0.0.99", ts="2026-12-23T10:00:02.000Z"),
            _access_record(4, path="/health", ts="2026-12-23T10:00:02.000Z"),
            _access_record(6, ts="2026-12-23T10:00:06.000Z"),
            _access_record(7, schema="ha01-access/v0", ts="2026-12-23T10:00:02.000Z"),
            _access_record(8, ts="2026-12-23T09:59:59.000Z"),
        ]
        return [json.dumps(item, ensure_ascii=False) for item in records]

    def test_filters_whitelist_dedup_and_sorts(self):
        result = self.lib.select_access_records(
            self._lines(), "10.0.0.2",
            since="2026-12-23T10:00:00.000Z", until="2026-12-23T10:00:05.000Z")
        self.assertIsInstance(result, list)
        self.assertEqual([item["seq"] for item in result], [2, 5],
                         "应过滤 schema/client/path/ts，按 seq 去重并升序排列")
        for item in result:
            self.assertLessEqual(set(item), ACCESS_FIELDS,
                                 "只能输出白名单字段，实际多出: %r" % (set(item) - ACCESS_FIELDS))
            self.assertNotIn("headers", item)
            self.assertNotIn("authorization", item)
            self.assertNotIn("cookie", item)
            self.assertEqual(item["client"], "10.0.0.2")
            self.assertEqual(item["path"], "/simulate")
            self.assertEqual(item["schema"], "ha01-access/v1")
        by_seq = {item["seq"]: item for item in result}
        self.assertEqual(by_seq[5]["upstream"], "simulation-2")
        self.assertEqual(by_seq[2]["request"],
                         {"caseId": "two-bus-20kv-v1", "loadFactor": 0.5})

    def test_time_bounds_optional(self):
        result = self.lib.select_access_records(self._lines(), "10.0.0.2")
        self.assertEqual([item["seq"] for item in result], [2, 5, 6, 8],
                         "未给 since/until 时不应按时间过滤")


class AttachReplicasTest(LibTest):
    def test_unique_match_ambiguous_missing_and_non_success(self):
        probes = [
            _make_probe(0, 0.0, request={"caseId": "two-bus-20kv-v1", "loadFactor": 0.61}),
            _make_probe(1, 1.0, request={"caseId": "three-bus-20kv-v1", "loads": [
                {"busId": "BUS-A", "pMw": 1.0, "qMvar": 0.2},
                {"busId": "BUS-B", "pMw": 0.9, "qMvar": 0.1}]}),
            _make_probe(2, 2.0, http_status=503, error_code=FAULT_CODE,
                        request={"caseId": "two-bus-20kv-v1", "loadFactor": 0.63}),
            _make_probe(3, 3.0, request={"caseId": "two-bus-20kv-v1", "loadFactor": 0.64}),
            _make_probe(4, 4.0, request={"caseId": "two-bus-20kv-v1", "loadFactor": 0.65}),
            _make_probe(5, 5.0, request={"caseId": "two-bus-20kv-v1", "loadFactor": 0.66}),
        ]
        for probe in probes:
            probe["replica"] = None
        records = [
            _access_record(1, request=probes[0]["request"], upstream="simulation-1"),
            _access_record(2, request=probes[1]["request"], upstream="simulation-2"),
            _access_record(3, request=probes[4]["request"], upstream="simulation-1"),
            _access_record(4, request=probes[4]["request"], upstream="simulation-2"),
            _access_record(5, request=probes[5]["request"], upstream="simulation-1"),
            _access_record(6, request=probes[5]["request"], upstream="simulation-2",
                           outcome="upstream_error", status=502),
        ]
        result = self.lib.attach_replicas(probes, records)
        if isinstance(result, list):
            probes = result
        by_run = {probe["runId"]: probe for probe in probes}
        self.assertEqual(by_run["run-00"]["replica"], "simulation-1",
                         "唯一成功记录应写入 replica")
        self.assertEqual(by_run["run-01"]["replica"], "simulation-2")
        self.assertIsNone(by_run["run-02"]["replica"], "失败 probe 不应写 replica")
        self.assertIsNone(by_run["run-03"]["replica"], "找不到记录时 replica 应为 None")
        self.assertIsNone(by_run["run-04"]["replica"],
                          "同一 request 有多条成功记录时 replica 应为 None")
        self.assertEqual(by_run["run-05"]["replica"], "simulation-1",
                         "非 success 记录不应参与匹配")


class EvaluateScenarioTest(LibTest):
    def _window(self, probes, *, total_before=None, total_after=None, history_patch=None):
        summary = self.lib.summarize_window(probes)
        rows = [_history_row(probe) for probe in probes]
        history = self.lib.reconcile_history(
            probes, rows, total_before=total_before, total_after=total_after)
        if history_patch is not None:
            history = dict(history)
            history_patch(history)
        window = dict(summary)
        window["history"] = history
        return window

    def _scenario(self, normal=None, fault=None, recovery=None, *,
                  sec_first=2.0, sec_rejoin=3.5, isolation=True):
        target, survivor = "simulation-1", "simulation-2"
        if normal is None:
            normal = self._window(self._normal_probes())
        if fault is None:
            fault = self._window(self._fault_probes())
        if recovery is None:
            recovery = self._window(self._recovery_probes())
        return {
            "name": "stop-simulation-1",
            "target": target,
            "survivor": survivor,
            "windows": {"normal": normal, "fault": fault, "recovery": recovery},
            "recovery": {"secToFirstSuccess": sec_first, "secToRejoin": sec_rejoin},
            "isolationUnchanged": isolation,
        }

    def _normal_probes(self):
        return [
            _make_probe(i, float(i),
                        replica=("simulation-1" if i % 2 == 0 else "simulation-2"))
            for i in range(8)
        ]

    def _fault_probes(self):
        probes = [
            _make_probe(0, 0.0, replica="simulation-2"),
            _make_probe(1, 1.0, http_status=503, error_code=FAULT_CODE),
        ]
        probes += [_make_probe(i, float(i), replica="simulation-2") for i in range(2, 20)]
        return probes

    def _recovery_probes(self):
        replicas = ["simulation-1", "simulation-2", "simulation-1", "simulation-2",
                    "simulation-1", "simulation-2", "simulation-2", "simulation-2"]
        return [_make_probe(i, float(i), replica=replica)
                for i, replica in enumerate(replicas)]

    def test_compliant_scenario_passes_with_default_thresholds(self):
        defaults = getattr(self.lib, "DEFAULT_THRESHOLDS", None)
        self.assertIsInstance(defaults, Mapping, "必须提供 DEFAULT_THRESHOLDS 映射")
        self.assertTrue(defaults, "DEFAULT_THRESHOLDS 不应为空")
        scenario = self._scenario()
        failures = self.lib.evaluate_scenario(copy.deepcopy(scenario))
        self.assertEqual(failures, [], "合规场景应通过，实际失败项: %r" % (failures,))
        failures = self.lib.evaluate_scenario(copy.deepcopy(scenario), thresholds=defaults)
        self.assertEqual(failures, [], "显式传入 DEFAULT_THRESHOLDS 也应通过")

    def test_empty_failure_fault_window_does_not_trigger_late_code(self):
        fault = self._window([
            _make_probe(i, float(i), replica="simulation-2") for i in range(10)
        ])
        self.assertIsNone(fault["firstFailure"], "无失败故障窗口 firstFailure 应为 None")
        scenario = self._scenario(fault=fault)
        codes = _codes_from(self, copy.deepcopy(scenario))
        self.assertNotIn("FAULT_FIRST_FAILURE_LATE", codes,
                         "无失败时不应触发 FAULT_FIRST_FAILURE_LATE")
        self.assertEqual(codes, [], "无失败但其余合规的故障窗口应通过，实际: %r" % (codes,))

    def test_normal_failure_codes(self):
        probes_rate = [
            _make_probe(0, 0.0, replica="simulation-1"),
            _make_probe(1, 1.0, replica="simulation-2"),
            _make_probe(2, 2.0, replica="simulation-1"),
            _make_probe(3, 3.0, replica="simulation-2"),
        ] + [_make_probe(i, float(i), http_status=503, error_code=FAULT_CODE)
             for i in range(4, 8)]
        cases = {
            "NORMAL_SUCCESS_RATE": self._window(probes_rate),
            "NORMAL_REPLICA_COVERAGE": self._window(
                [_make_probe(0, 0.0, replica="simulation-1")]
                + [_make_probe(i, float(i), replica="simulation-2") for i in range(1, 8)]),
            "NORMAL_HISTORY": self._window(
                self._normal_probes(), total_before=10, total_after=10),
        }
        for code, normal in cases.items():
            with self.subTest(code=code):
                scenario = self._scenario(normal=normal)
                codes = _codes_from(self, copy.deepcopy(scenario))
                self.assertEqual(set(codes), {code},
                                 "应只报 %s，实际: %r" % (code, codes))
        with self.subTest(code="NORMAL_HISTORY_DELTA"):
            normal = self._window(
                self._normal_probes(),
                history_patch=lambda hist: hist.update({"ok": True, "delta": 0}))
            scenario = self._scenario(normal=normal)
            codes = _codes_from(self, copy.deepcopy(scenario))
            self.assertEqual(set(codes), {"NORMAL_HISTORY"},
                             "history.ok 为真但 delta!=requests 时仍应报 NORMAL_HISTORY，实际: %r" % (codes,))

    def test_fault_failure_codes(self):
        rate_probes = []
        for i in range(20):
            if i % 2 == 0:
                rate_probes.append(_make_probe(i, float(i), http_status=503,
                                               error_code=FAULT_CODE))
            else:
                rate_probes.append(_make_probe(i, float(i), replica="simulation-2"))
        unavailable_probes = [
            _make_probe(0, 0.0, replica="simulation-2"),
            _make_probe(1, 1.0, http_status=503, error_code=FAULT_CODE),
        ] + [_make_probe(i, 10.0 + (i - 2), replica="simulation-2") for i in range(2, 20)]
        target_served_probes = [_make_probe(0, 0.0, replica="simulation-1")] + [
            _make_probe(i, float(i), replica="simulation-2") for i in range(1, 20)]
        late_probes = [
            _make_probe(0, 0.0, replica="simulation-2"),
            _make_probe(1, 1.0, replica="simulation-2"),
            _make_probe(2, 5.0, http_status=503, error_code=FAULT_CODE),
        ] + [_make_probe(i, 6.0 + (i - 3), replica="simulation-2") for i in range(3, 20)]
        cases = {
            "FAULT_SUCCESS_RATE": self._window(rate_probes),
            "FAULT_UNAVAILABLE": self._window(unavailable_probes),
            "FAULT_TARGET_SERVED": self._window(target_served_probes),
            "FAULT_FIRST_FAILURE_LATE": self._window(late_probes),
            "FAULT_HISTORY": self._window(
                self._fault_probes(), total_before=100, total_after=100),
        }
        for code, fault in cases.items():
            with self.subTest(code=code):
                scenario = self._scenario(fault=fault)
                codes = _codes_from(self, copy.deepcopy(scenario))
                self.assertEqual(set(codes), {code},
                                 "应只报 %s，实际: %r" % (code, codes))
        with self.subTest(code="FAULT_TARGET_SERVED_NO_LATE"):
            schedule = ["simulation-1" if i == 0 else "simulation-2" for i in range(20)]
            fault = self._window([
                _make_probe(i, float(i), replica=schedule[i]) for i in range(20)])
            codes = _codes_from(self, copy.deepcopy(self._scenario(fault=fault)))
            self.assertIn("FAULT_TARGET_SERVED", codes)
            self.assertNotIn("FAULT_FIRST_FAILURE_LATE", codes)

    def test_recovery_failure_codes(self):
        short_probes = [_make_probe(0, 0.0, replica="simulation-1")] + [
            _make_probe(i, float(i), replica="simulation-2") for i in range(1, 8)]
        cases = {
            "RECOVERY_FIRST_SUCCESS": self._scenario(sec_first=30.0),
            "RECOVERY_REJOIN": self._scenario(sec_rejoin=30.0),
            "RECOVERY_REPLICA_COVERAGE": self._scenario(recovery=self._window(short_probes)),
            "RECOVERY_HISTORY": self._scenario(recovery=self._window(
                self._recovery_probes(), total_before=0, total_after=0)),
        }
        for code, scenario in cases.items():
            with self.subTest(code=code):
                codes = _codes_from(self, copy.deepcopy(scenario))
                self.assertEqual(set(codes), {code},
                                 "应只报 %s，实际: %r" % (code, codes))

    def test_isolation_changed(self):
        scenario = self._scenario(isolation=False)
        codes = _codes_from(self, copy.deepcopy(scenario))
        self.assertEqual(set(codes), {"ISOLATION_CHANGED"},
                         "隔离未保持应只报 ISOLATION_CHANGED，实际: %r" % (codes,))


if __name__ == "__main__":
    unittest.main()
