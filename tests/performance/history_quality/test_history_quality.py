"""Offline contract tests for run_perf history validation and PERF-02 final history.

Frozen against records/sprint-3/B3/history-quality/run/requirements.md.
All integration tests patch login/http_request/run_stage/sample_docker_stats and
write reports only to temporary directories; no network, Docker, or benchmark runs.
"""
from __future__ import annotations

import io
import json
import os
import sys
import tempfile
import unittest
from contextlib import contextmanager, redirect_stderr, redirect_stdout
from unittest import mock

import run_perf


R1 = {
    "runId": "00000000-0000-4000-8000-000000000001",
    "caseId": "two-bus-20kv-v1",
    "loadFactor": 1.25,
    "createdAt": "2026-12-18T08:00:00Z",
    "status": "SUCCESS",
}
R2 = {
    "runId": "00000000-0000-4000-8000-000000000002",
    "caseId": "two-bus-20kv-v1",
    "loadFactor": 1.25,
    "createdAt": "2026-12-18T08:00:00Z",
    "status": "SUCCESS",
}

_UNSET = object()


def history_payload(data, total, total_pages=0, has_next=False):
    return {
        "data": data,
        "totalElements": total,
        "totalPages": total_pages,
        "hasNext": has_next,
    }


def http_response(status, body, latency=1.0, error=None):
    text = body if isinstance(body, str) else json.dumps(body)
    return status, text, latency, error


def fake_stage(concurrency, duration_sec):
    """Fresh minimal stage dict; main adds containerStatsAfter per stage."""
    return {
        "concurrency": concurrency,
        "durationSec": 0.0,
        "totalRequests": 0,
        "businessSuccess": 0,
        "errorCount": 0,
        "errorRatePct": 0.0,
        "throughputRps": 0.0,
        "latencyMs": {"min": 0.0, "p50": 0.0, "p95": 0.0, "p99": 0.0, "max": 0.0},
        "errors": {},
    }


class HistoryValidationSampleTests(unittest.TestCase):
    """requirements.md section 2: 10 frozen samples plus legacy behavior."""

    def _assert_validation(self, label, payload, expected_total, expected, page=_UNSET):
        text = payload if isinstance(payload, str) else json.dumps(payload)
        if page is _UNSET:
            actual = run_perf.validate_history_response(200, text, expected_total)
        else:
            actual = run_perf.validate_history_response(
                200, text, expected_total, page=page
            )
        self.assertEqual(
            actual,
            expected,
            f"{label}：三元组 (ok, reason, total) 不符合冻结契约",
        )

    def test_sample_01_legal_empty_library(self):
        self._assert_validation(
            "样本 #1（合法空库，page=0 默认）",
            {"data": [], "totalElements": 0, "totalPages": 0, "hasNext": False},
            0,
            (True, "ok", 0),
        )

    def test_sample_02_legal_nonempty_first_page_with_partial_rows(self):
        self._assert_validation(
            "样本 #2（合法非空首页，total=3 仅返回 1 行）",
            {"data": [R1], "totalElements": 3, "totalPages": 3, "hasNext": True},
            3,
            (True, "ok", 3),
        )

    def test_sample_03_total_bool_true(self):
        self._assert_validation(
            "样本 #3（total 为布尔 true）",
            {"data": [R1], "totalElements": True, "totalPages": 1, "hasNext": False},
            None,
            (False, "total_bool", None),
        )

    def test_sample_04_total_string(self):
        self._assert_validation(
            "样本 #4（total 为字符串）",
            {"data": [R1], "totalElements": "3", "totalPages": 1, "hasNext": False},
            None,
            (False, "total_string", None),
        )

    def test_sample_05_total_negative(self):
        self._assert_validation(
            "样本 #5（total 为负数）",
            {"data": [], "totalElements": -1, "totalPages": 0, "hasNext": False},
            None,
            (False, "total_negative", None),
        )

    def test_sample_06_total_float(self):
        self._assert_validation(
            "样本 #6（total 为小数 3.5）",
            {"data": [R1], "totalElements": 3.5, "totalPages": 1, "hasNext": False},
            None,
            (False, "total_not_int", None),
        )

    def test_sample_07_empty_first_page_with_positive_total(self):
        self._assert_validation(
            "样本 #7（total>0 而首页空）",
            {"data": [], "totalElements": 3, "totalPages": 1, "hasNext": False},
            3,
            (False, "empty_first_page", 3),
        )

    def test_sample_08_rows_exceed_total_on_first_page(self):
        self._assert_validation(
            "样本 #8（首页行数大于总数）",
            {"data": [R1, R2], "totalElements": 1, "totalPages": 1, "hasNext": False},
            1,
            (False, "rows_exceed_total", 1),
        )

    def test_sample_09_total_changed(self):
        self._assert_validation(
            "样本 #9（total 与 expected 不同）",
            {"data": [R1], "totalElements": 4, "totalPages": 4, "hasNext": True},
            3,
            (False, "total_changed", 4),
        )

    def test_sample_10_beyond_last_empty_page_allowed(self):
        self._assert_validation(
            "样本 #10（越末空页，page=2，首页判定不适用）",
            {"data": [], "totalElements": 3, "totalPages": 3, "hasNext": False},
            3,
            (True, "ok", 3),
            page=2,
        )

    def test_legacy_http_500_is_not_parsed(self):
        self.assertEqual(
            run_perf.validate_history_response(500, "<html>upstream error</html>", None),
            (False, "http_500", None),
            "既有行为回归：HTTP 500 非 JSON 应返回 (False, 'http_500', None)",
        )

    def test_legacy_bad_json_is_parse_json_decode_error(self):
        self.assertEqual(
            run_perf.validate_history_response(
                200, '{"data": [], "totalElements": 3', None
            ),
            (False, "parse_JSONDecodeError", None),
            "既有行为回归：坏 JSON 应返回 parse_JSONDecodeError 且 total=None",
        )

    def test_legacy_missing_total_elements_is_parse_key_error(self):
        payload = {"data": [], "totalPages": 0, "hasNext": False}
        self.assertEqual(
            run_perf.validate_history_response(200, json.dumps(payload), None),
            (False, "parse_KeyError", None),
            "既有行为回归：缺 totalElements 应返回 parse_KeyError 且 total=None",
        )

    def test_legacy_data_not_array_is_bad_data(self):
        payload = {"data": {}, "totalElements": 3, "totalPages": 1, "hasNext": False}
        self.assertEqual(
            run_perf.validate_history_response(200, json.dumps(payload), None),
            (False, "bad_data", 3),
            "既有行为回归：data 非数组应返回 (False, 'bad_data', 3)",
        )

    def test_total_bool_false_is_rejected(self):
        self._assert_validation(
            "边界（total 为布尔 false）",
            {"data": [R1], "totalElements": False, "totalPages": 1, "hasNext": False},
            None,
            (False, "total_bool", None),
        )

    def test_total_non_int_variants_are_rejected(self):
        variants = (
            ("float 3.0", 3.0),
            ("null", None),
            ("object", {"value": 3}),
            ("array", [3]),
        )
        for label, total in variants:
            with self.subTest(total=label):
                payload = {
                    "data": [R1],
                    "totalElements": total,
                    "totalPages": 1,
                    "hasNext": False,
                }
                self._assert_validation(
                    f"边界（total 为 {label}）",
                    payload,
                    None,
                    (False, "total_not_int", None),
                )

    def test_non_first_page_rows_exceed_total_rejected(self):
        payload = {
            "data": [R1, R2],
            "totalElements": 1,
            "totalPages": 1,
            "hasNext": False,
        }
        actual = run_perf.validate_history_response(
            200, json.dumps(payload), 1, 2
        )
        self.assertEqual(
            actual,
            (False, "rows_exceed_total", 1),
            "边界（page=2 作为第 4 个位置参数）：非首页行数超总数也应返回 rows_exceed_total",
        )

    def test_check_order_precedence_for_combined_errors(self):
        cases = (
            (
                "bool total + data 非数组",
                {"data": {}, "totalElements": True, "totalPages": 1, "hasNext": False},
                None,
                (False, "total_bool", None),
            ),
            (
                "str total + data 非数组",
                {"data": {}, "totalElements": "3", "totalPages": 1, "hasNext": False},
                None,
                (False, "total_string", None),
            ),
            (
                "data 非数组 + expected 不同",
                {"data": {}, "totalElements": 3, "totalPages": 1, "hasNext": False},
                4,
                (False, "bad_data", 3),
            ),
            (
                "首页空页 + expected 不同",
                {"data": [], "totalElements": 3, "totalPages": 1, "hasNext": False},
                4,
                (False, "empty_first_page", 3),
            ),
            (
                "首页行数超总数 + expected 不同",
                {"data": [R1, R2], "totalElements": 1, "totalPages": 1, "hasNext": False},
                4,
                (False, "rows_exceed_total", 1),
            ),
        )
        for label, payload, expected_total, expected in cases:
            with self.subTest(case=label):
                self._assert_validation(
                    f"检查顺序（{label}）", payload, expected_total, expected
                )


class HistoryMainIntegrationTests(unittest.TestCase):
    """requirements.md section 3: offline main() scenarios A-D (+ final failure boundary)."""

    @contextmanager
    def _offline_main(self, history_responses, output_path):
        responses = list(history_responses)
        argv = [
            "run_perf.py",
            "--base-url",
            "http://offline.invalid",
            "--warmup-sec",
            "0",
            "--stage-sec",
            "0",
            "--levels",
            "1",
            "--output",
            output_path,
        ]

        def fake_http_request(*args, **kwargs):
            if not responses:
                raise AssertionError(
                    "http_request 被调用次数超过初始/末次两次，历史请求序列已耗尽"
                )
            return responses.pop(0)

        def fake_run_stage(concurrency, duration_sec, fn):
            return fake_stage(concurrency, duration_sec)

        with (
            mock.patch.object(
                run_perf, "login", return_value="offline-token"
            ) as login_mock,
            mock.patch.object(
                run_perf, "http_request", side_effect=fake_http_request
            ) as http_mock,
            mock.patch.object(
                run_perf, "run_stage", side_effect=fake_run_stage
            ) as stage_mock,
            mock.patch.object(
                run_perf, "sample_docker_stats", return_value=[]
            ) as docker_mock,
            mock.patch.object(sys, "argv", argv),
            mock.patch.dict(
                os.environ,
                {"SC_SIM_USER": "offline-user", "SC_SIM_PASS": "offline-pass"},
            ),
        ):
            yield {
                "http": http_mock,
                "login": login_mock,
                "stage": stage_mock,
                "docker": docker_mock,
            }

    def _invoke_main(self):
        stdout = io.StringIO()
        with redirect_stdout(stdout), redirect_stderr(io.StringIO()):
            return run_perf.main(), stdout.getvalue()

    def _read_report(self, output_path):
        self.assertTrue(
            os.path.exists(output_path), f"应生成 --output 指定的报告文件：{output_path}"
        )
        with open(output_path, encoding="utf-8") as fh:
            return json.load(fh)

    def test_integration_a_final_empty_first_page_contradicts_matching_total(self):
        initial = http_response(200, history_payload([R1], 3, 3, True))
        final = http_response(200, history_payload([], 3, 1, False))
        with tempfile.TemporaryDirectory() as tmp:
            output = os.path.join(tmp, "perf-history-quality-a.json")
            with self._offline_main([initial, final], output) as mocks:
                rc, _ = self._invoke_main()
                self.assertEqual(
                    mocks["http"].call_count,
                    2,
                    "集成场景A：http_request 应仅被调用两次（初始、末次）",
                )
            self.assertEqual(rc, 0, "集成场景A：末次历史非法不应改变退出码")
            perf02 = self._read_report(output)["perf02"]
            self.assertEqual(
                perf02["historyTotalBefore"], 3, "集成场景A：初始合法总数应为 3"
            )
            self.assertEqual(
                perf02["historyTotalAfter"], 3, "集成场景A：末次返回的 total 应为 3"
            )
            self.assertIs(
                perf02["historyAfterValid"],
                False,
                "集成场景A：同 total 但末次首页为空，historyAfterValid 应为 false",
            )
            self.assertEqual(
                perf02["historyAfterReason"],
                "empty_first_page",
                "集成场景A：historyAfterReason 应保留 empty_first_page",
            )
            self.assertIs(
                perf02["historyUnchanged"],
                False,
                "集成场景A：historyAfterValid=false 时 historyUnchanged 必须为 false",
            )

    def test_integration_b_valid_but_total_changed(self):
        initial = http_response(200, history_payload([R1], 3, 3, True))
        final = http_response(200, history_payload([R1], 4, 4, True))
        with tempfile.TemporaryDirectory() as tmp:
            output = os.path.join(tmp, "perf-history-quality-b.json")
            with self._offline_main([initial, final], output) as mocks:
                rc, _ = self._invoke_main()
                self.assertEqual(
                    mocks["http"].call_count,
                    2,
                    "集成场景B：http_request 应仅被调用两次（初始、末次）",
                )
            self.assertEqual(rc, 0, "集成场景B：合法末次响应不应改变退出码")
            perf02 = self._read_report(output)["perf02"]
            self.assertEqual(
                perf02["historyTotalBefore"], 3, "集成场景B：初始合法总数应为 3"
            )
            self.assertEqual(
                perf02["historyTotalAfter"], 4, "集成场景B：末次 total 应更新为 4"
            )
            self.assertIs(
                perf02["historyAfterValid"],
                True,
                "集成场景B：合法末次响应 historyAfterValid 应为 true",
            )
            self.assertEqual(
                perf02["historyAfterReason"],
                "ok",
                "集成场景B：合法末次响应 historyAfterReason 应为 ok",
            )
            self.assertIs(
                perf02["historyUnchanged"],
                False,
                "集成场景B：total 变化且合法，historyUnchanged 应为 false",
            )

    def test_integration_c_valid_and_unchanged_regression(self):
        initial = http_response(200, history_payload([R1], 3, 3, True))
        final = http_response(200, history_payload([R1], 3, 3, False))
        with tempfile.TemporaryDirectory() as tmp:
            output = os.path.join(tmp, "perf-history-quality-c.json")
            with self._offline_main([initial, final], output) as mocks:
                rc, stdout = self._invoke_main()
                self.assertEqual(
                    mocks["http"].call_count,
                    2,
                    "集成场景C：http_request 应仅被调用两次（初始、末次）",
                )
            self.assertEqual(rc, 0, "集成场景C：合法且总数不变不应改变退出码")
            report = self._read_report(output)
            perf02 = report["perf02"]
            self.assertEqual(
                perf02["historyTotalBefore"], 3, "集成场景C：初始合法总数应为 3"
            )
            self.assertEqual(
                perf02["historyTotalAfter"], 3, "集成场景C：末次返回的 total 应为 3"
            )
            self.assertIs(
                perf02["historyAfterValid"],
                True,
                "集成场景C：合法末次响应 historyAfterValid 应为 true",
            )
            self.assertEqual(
                perf02["historyAfterReason"],
                "ok",
                "集成场景C：合法末次响应 historyAfterReason 应为 ok",
            )
            self.assertIs(
                perf02["historyUnchanged"],
                True,
                "集成场景C：合法且 total 不变，historyUnchanged 应为 true",
            )
            config = report["config"]
            self.assertEqual(
                config["historyPage"], 0, "集成场景C：config.historyPage 应保持为 0"
            )
            self.assertEqual(
                config["historyPageSize"],
                20,
                "集成场景C：config.historyPageSize 应保持默认 20",
            )
            self.assertEqual(
                report["statsBefore"], [], "集成场景C：statsBefore 应保留样本值"
            )
            self.assertIn(
                "warmup", report["perf01"], "集成场景C：perf01.warmup 应保留"
            )
            self.assertEqual(
                len(report["perf01"]["stages"]),
                1,
                "集成场景C：perf01.stages 应与 --levels 1 对应",
            )
            self.assertIn(
                "warmup", perf02, "集成场景C：perf02.warmup 应保留"
            )
            self.assertEqual(
                len(perf02["stages"]),
                1,
                "集成场景C：perf02.stages 应与 --levels 1 对应",
            )
            self.assertEqual(
                json.loads(stdout),
                report,
                "集成场景C：报告应原样打印到 stdout 并写入 --output",
            )

    def test_integration_d_initial_total_bool_aborts_without_report(self):
        initial = http_response(200, history_payload([], True, 0, False))
        with tempfile.TemporaryDirectory() as tmp:
            output = os.path.join(tmp, "perf-history-quality-d.json")
            with self._offline_main([initial], output) as mocks:
                with self.assertRaises(
                    RuntimeError,
                    msg="集成场景D：初始历史响应 total 为 bool 时应抛 RuntimeError",
                ) as ctx:
                    self._invoke_main()
                self.assertEqual(
                    mocks["http"].call_count,
                    1,
                    "集成场景D：初始失败后不得再请求末次历史，http_request 应只调用 1 次",
                )
                self.assertFalse(
                    os.path.exists(output),
                    "集成场景D：初始失败不应生成报告文件",
                )
                message = str(ctx.exception)
                self.assertIn(
                    "status=200",
                    message,
                    "集成场景D：RuntimeError 消息应含 status=200",
                )
                self.assertIn(
                    "reason=total_bool",
                    message,
                    "集成场景D：RuntimeError 消息应含 reason=total_bool",
                )

    def test_integration_e_final_http_failure_keeps_reason_and_none_total(self):
        initial = http_response(200, history_payload([R1], 3, 3, False))
        final = http_response(0, "", 5.0, "TimeoutError")
        with tempfile.TemporaryDirectory() as tmp:
            output = os.path.join(tmp, "perf-history-quality-e.json")
            with self._offline_main([initial, final], output) as mocks:
                rc, _ = self._invoke_main()
                self.assertEqual(
                    mocks["http"].call_count,
                    2,
                    "集成场景E：http_request 应仅被调用两次（初始、末次）",
                )
            self.assertEqual(rc, 0, "集成场景E：末次 http_0 不应改变退出码")
            perf02 = self._read_report(output)["perf02"]
            self.assertEqual(
                perf02["historyTotalBefore"], 3, "集成场景E：初始合法总数应为 3"
            )
            self.assertIsNone(
                perf02["historyTotalAfter"],
                "集成场景E：末次非法时 historyTotalAfter 应为 null",
            )
            self.assertIs(
                perf02["historyAfterValid"],
                False,
                "集成场景E：末次 http_0 时 historyAfterValid 应为 false",
            )
            self.assertEqual(
                perf02["historyAfterReason"],
                "http_0",
                "集成场景E：末次失败应保留原始 reason=http_0",
            )
            self.assertIs(
                perf02["historyUnchanged"],
                False,
                "集成场景E：末次非法时 historyUnchanged 应为 false",
            )


if __name__ == "__main__":
    unittest.main()
