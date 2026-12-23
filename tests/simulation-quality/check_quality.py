"""Offline quality checker for three-bus simulation responses (issue #68).

Standard-library only; no Flask, pandapower, Docker, or network access.
Expected values are computed at run time by the independent oracle
``app/deliverable/productservices/simulation/three_reference.py``.
"""
import argparse
import importlib.util
import json
import math
from pathlib import Path
import sys


SUITE_DIR = Path(__file__).resolve().parent
REPO_ROOT = SUITE_DIR.parent.parent
REFERENCE_PATH = (
    REPO_ROOT
    / "app"
    / "deliverable"
    / "productservices"
    / "simulation"
    / "three_reference.py"
)
DEFAULT_SAMPLES_PATH = SUITE_DIR / "tests" / "samples.json"

CASE_ID = "three-bus-20kv-v1"
# Asymmetric P input: BUS-A(1, .3), BUS-B(1.5, .3); archive http-extra.txt:9.
P_INPUT = (1, .3, 1.5, .3)
TOP_LEVEL_FIELDS = ("caseId", "converged", "buses", "lines")
GROUP_SPECS = (
    ("buses", "voltagePu", "节点"),
    ("lines", "loadingPercent", "线路"),
)

_REFERENCE_MODULE = None


def _finding(field, id_, code, reason):
    return {
        "field": str(field),
        "id": str(id_),
        "code": str(code),
        "reason": str(reason),
    }


def _load_reference_module():
    global _REFERENCE_MODULE
    if _REFERENCE_MODULE is None:
        if not REFERENCE_PATH.is_file():
            raise RuntimeError(f"独立参考模块不存在: {REFERENCE_PATH}")
        spec = importlib.util.spec_from_file_location(
            "issue68_check_quality_three_reference", REFERENCE_PATH
        )
        if spec is None or spec.loader is None:
            raise RuntimeError(f"无法加载独立参考模块: {REFERENCE_PATH}")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        _REFERENCE_MODULE = module
    return _REFERENCE_MODULE


def _reference():
    return _load_reference_module().reference(*P_INPUT)


def _split_expected(expected):
    buses = {}
    lines = {}
    for key, value in expected.items():
        key = str(key)
        if key.startswith("BUS-"):
            buses[key] = value
        elif key.startswith("LINE-"):
            lines[key] = value
    return buses, lines


def _is_finite_number(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    try:
        return math.isfinite(value)
    except (TypeError, ValueError, OverflowError):
        return False


def _within_tolerance(value, reference_value, tolerance):
    try:
        return math.isclose(
            value, reference_value, rel_tol=0.0, abs_tol=tolerance
        )
    except (TypeError, ValueError, OverflowError):
        return False


def _validate_rows(group, value_field, label, rows, refs, tolerance):
    findings = []
    if len(rows) != len(refs):
        findings.append(
            _finding(
                group,
                group,
                "row_count",
                f"{group} 行数 {len(rows)} 与参考 {len(refs)} 行不符",
            )
        )

    seen = {}
    for index, row in enumerate(rows):
        if not isinstance(row, dict):
            findings.append(
                _finding(
                    f"{group}[{index}]",
                    "",
                    "schema",
                    f"{group} 第 {index} 行必须是对象 (dict)，"
                    f"实际类型为 {type(row).__name__}",
                )
            )
            continue

        raw_id = row.get("id")
        row_id = raw_id if isinstance(raw_id, str) and raw_id.strip() else ""

        expected_keys = {"id", value_field}
        for key in expected_keys:
            if key not in row:
                findings.append(
                    _finding(
                        f"{group}[].{key}",
                        row_id,
                        "schema",
                        f"{group} 第 {index} 行缺少字段 {key!r}",
                    )
                )
        for key in row.keys():
            if key not in expected_keys:
                findings.append(
                    _finding(
                        f"{group}[].{key}",
                        row_id,
                        "schema",
                        f"{group} 第 {index} 行出现意外字段 {key!r}",
                    )
                )

        if "id" in row:
            if not isinstance(raw_id, str):
                findings.append(
                    _finding(
                        f"{group}[].id",
                        "",
                        "schema",
                        f"{group} 第 {index} 行 id 必须是字符串，"
                        f"实际为 {type(raw_id).__name__}: {raw_id!r}",
                    )
                )
            elif not raw_id.strip():
                findings.append(
                    _finding(
                        f"{group}[].id",
                        "",
                        "schema",
                        f"{group} 第 {index} 行 id 不能为空字符串",
                    )
                )
            else:
                seen[raw_id] = seen.get(raw_id, 0) + 1

        if value_field in row:
            value = row[value_field]
            if not _is_finite_number(value):
                findings.append(
                    _finding(
                        f"{group}[].{value_field}",
                        row_id,
                        "schema",
                        f"{group} 第 {index} 行 {value_field} 必须是有限数值"
                        f"（非 bool），实际为 {type(value).__name__}: {value!r}",
                    )
                )
            elif row_id and row_id in refs:
                reference_value = refs[row_id]
                if not _within_tolerance(value, reference_value, tolerance):
                    try:
                        diff = abs(value - reference_value)
                        diff_text = f"{diff:.6g}"
                    except (TypeError, ValueError, OverflowError):
                        diff_text = "nan"
                    findings.append(
                        _finding(
                            f"{group}[].{value_field}",
                            row_id,
                            "value_tolerance",
                            f"{label} {row_id} 的 {value_field}={value!r} "
                            f"与参考值 {reference_value!r} 偏差 {diff_text}，"
                            f"超过容差 {tolerance:g}",
                        )
                    )

    for row_id, count in seen.items():
        if count > 1:
            findings.append(
                _finding(
                    f"{group}[].id",
                    row_id,
                    "duplicate_id",
                    f"{label} ID {row_id!r} 重复出现 {count} 次",
                )
            )
    for row_id in refs.keys():
        if row_id not in seen:
            findings.append(
                _finding(
                    f"{group}[].id",
                    row_id,
                    "missing_id",
                    f"缺少参考中的{label} ID {row_id!r}",
                )
            )
    for row_id in seen.keys():
        if row_id not in refs:
            findings.append(
                _finding(
                    f"{group}[].id",
                    row_id,
                    "unexpected_id",
                    f"出现参考中不存在的{label} ID {row_id!r}",
                )
            )
    return findings


def validate(response, expected=None, voltage_tol=1e-8, loading_tol=1e-5):
    """Validate one three-bus response and return all findings (no early exit)."""
    findings = []
    if expected is None:
        expected = _reference()
    bus_refs, line_refs = _split_expected(expected)
    refs_by_group = {"buses": bus_refs, "lines": line_refs}
    tols_by_group = {"buses": voltage_tol, "lines": loading_tol}

    if not isinstance(response, dict):
        findings.append(
            _finding(
                "response",
                "",
                "schema",
                f"响应必须是 JSON 对象 (dict)，"
                f"实际类型为 {type(response).__name__}",
            )
        )
        return findings

    for key in TOP_LEVEL_FIELDS:
        if key not in response:
            findings.append(
                _finding(
                    "response", "", "schema", f"顶层缺少必需字段 {key!r}"
                )
            )
    for key in response.keys():
        if key not in TOP_LEVEL_FIELDS:
            findings.append(
                _finding(
                    "response", "", "schema", f"顶层出现意外字段 {key!r}"
                )
            )

    if "caseId" in response and response["caseId"] != CASE_ID:
        findings.append(
            _finding(
                "caseId",
                "",
                "schema",
                f"caseId 应为 {CASE_ID!r}，实际为 {response['caseId']!r}",
            )
        )
    if "converged" in response and response["converged"] is not True:
        findings.append(
            _finding(
                "converged",
                "",
                "schema",
                f"converged 必须为 true，实际为 {response['converged']!r}",
            )
        )

    for group, value_field, label in GROUP_SPECS:
        if group not in response:
            continue
        rows = response[group]
        if not isinstance(rows, list):
            findings.append(
                _finding(
                    group,
                    "",
                    "schema",
                    f"{group} 必须是数组 (list)，"
                    f"实际类型为 {type(rows).__name__}",
                )
            )
            continue
        findings.extend(
            _validate_rows(
                group,
                value_field,
                label,
                rows,
                refs_by_group[group],
                tols_by_group[group],
            )
        )
    return findings


def _evaluate_sample(sample, index):
    if isinstance(sample, dict):
        raw_id = sample.get("id")
        if isinstance(raw_id, str):
            sample_id = raw_id
        elif raw_id is None:
            sample_id = f"sample-{index}"
        else:
            sample_id = str(raw_id)
        expected = sample.get("expected")
        old_check = sample.get("old_check")
        response = sample.get("response")
    else:
        sample_id = f"sample-{index}"
        expected = None
        old_check = None
        response = None

    try:
        findings = validate(response)
        actual = "accept" if not findings else "reject"
    except Exception as exc:  # isolate single-sample failures
        findings = [
            _finding(
                "response",
                "",
                "error",
                f"校验异常: {type(exc).__name__}: {exc}",
            )
        ]
        actual = "error"
    return {
        "id": sample_id,
        "expected": expected,
        "actual": actual,
        "match": actual == expected,
        "findings": findings,
        "old_check": old_check,
    }


def _accumulate(counts, sample, result):
    kind = sample.get("kind") if isinstance(sample, dict) else None
    actual = result["actual"]
    if kind == "mutation":
        counts["fault_total"] += 1
        if actual == "reject":
            counts["fault_detected"] += 1
        required = (
            sample.get("required_findings") if isinstance(sample, dict) else None
        )
        if isinstance(required, list):
            counts["localized_total"] += 1
            observed = {
                (item.get("field"), item.get("id"), item.get("code"))
                for item in result["findings"]
                if isinstance(item, dict)
            }
            if actual == "reject" and all(
                isinstance(item, dict)
                and (item.get("field"), item.get("id"), item.get("code"))
                in observed
                for item in required
            ):
                counts["localized"] += 1
    elif kind == "normal":
        counts["normal_total"] += 1
        if actual == "reject":
            counts["false_rejects"] += 1
    if result["match"] is False:
        counts["mismatches"] += 1


def run_samples(samples):
    """Validate every sample independently; one failure never aborts the rest."""
    results = []
    counts = {
        "fault_detected": 0,
        "fault_total": 0,
        "false_rejects": 0,
        "normal_total": 0,
        "localized": 0,
        "localized_total": 0,
        "mismatches": 0,
    }
    for index, sample in enumerate(samples):
        result = _evaluate_sample(sample, index)
        results.append(result)
        _accumulate(counts, sample, result)
    return {"results": results, "counts": counts}


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="三节点仿真结果离线质量校验（GitHub #68）"
    )
    parser.add_argument(
        "--samples",
        default=str(DEFAULT_SAMPLES_PATH),
        help="样本 JSON 路径（默认 tests/simulation-quality/tests/samples.json）",
    )
    args = parser.parse_args(argv)

    try:
        data = json.loads(Path(args.samples).read_text(encoding="utf-8"))
        samples = data["samples"]
        if not isinstance(samples, list):
            raise TypeError("samples 必须是数组 (list)")
    except Exception as exc:
        print(f"读取样本失败: {type(exc).__name__}: {exc}")
        return 1

    summary = run_samples(samples)
    results = summary["results"]
    counts = summary["counts"]

    for result in results:
        findings = result["findings"]
        print(f"样本: {result['id']}")
        print(
            f"  预期: {result['expected']} | 实际: {result['actual']} | "
            f"符合: {result['match']}"
        )
        print(f"  旧检查: {result['old_check']}")
        print(f"  findings ({len(findings)}):")
        if not findings:
            print("    (无)")
        for finding in findings:
            print(
                f"    - field={finding['field']} | id={finding['id']} | "
                f"code={finding['code']} | reason={finding['reason']}"
            )
        print("")

    print("汇总:")
    print(
        f"故障检出: {counts['fault_detected']}/{counts['fault_total']}"
    )
    print(
        f"正常误报: {counts['false_rejects']}/{counts['normal_total']}"
    )
    print(f"可定位: {counts['localized']}/{counts['localized_total']}")
    print("旧检查: 不可比（变异不可注入，不记 0/4）")
    print(f"不符样本: {counts['mismatches']}/{len(results)}")

    ok = bool(results) and all(
        result["match"] is True and result["actual"] != "error"
        for result in results
    )
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
