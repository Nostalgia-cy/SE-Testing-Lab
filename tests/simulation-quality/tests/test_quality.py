"""Offline quality-check tests for issue #68 (three-bus P responses)."""
import copy
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock


TESTS_DIR = Path(__file__).resolve().parent
SUITE_DIR = TESTS_DIR.parent
REPO_ROOT = SUITE_DIR.parent.parent
SAMPLES_PATH = TESTS_DIR / "samples.json"
CHECKER_RELATIVE = "tests/simulation-quality/check_quality.py"
CHECKER_PATH = SUITE_DIR / "check_quality.py"
REFERENCE_PATH = (
    REPO_ROOT
    / "app"
    / "deliverable"
    / "productservices"
    / "simulation"
    / "three_reference.py"
)
OLD_DEPLOY_CHECK_PATH = REPO_ROOT / "deploy" / "check_simulation.py"
ARCHIVE_PATH = (
    REPO_ROOT / "records" / "sprint-3" / "S3" / "20261219" / "http-extra.txt"
)

SAMPLE_IDS = [
    "S0-original",
    "S1-reordered",
    "M1-swap-voltage",
    "M2-loading-unit",
    "M3-duplicate-node",
    "M4-drop-line",
]
NORMAL_IDS = SAMPLE_IDS[:2]
MUTATION_IDS = SAMPLE_IDS[2:]
P_INPUT = (1, .3, 1.5, .3)
VOLTAGE_TOL = 1e-8
LOADING_TOL = 1e-5
REQUIRED_FINDINGS = {
    "M1-swap-voltage": [
        {"field": "buses[].voltagePu", "id": "BUS-A", "code": "value_tolerance"},
        {"field": "buses[].voltagePu", "id": "BUS-B", "code": "value_tolerance"},
    ],
    "M2-loading-unit": [
        {"field": "lines[].loadingPercent", "id": "LINE-1", "code": "value_tolerance"},
        {"field": "lines[].loadingPercent", "id": "LINE-2", "code": "value_tolerance"},
    ],
    "M3-duplicate-node": [
        {"field": "buses[].id", "id": "BUS-A", "code": "duplicate_id"},
        {"field": "buses[].id", "id": "BUS-B", "code": "missing_id"},
    ],
    "M4-drop-line": [
        {"field": "lines[].id", "id": "LINE-2", "code": "missing_id"},
    ],
}


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load module from {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    try:
        spec.loader.exec_module(module)
    except BaseException:
        sys.modules.pop(name, None)
        raise
    return module


class QualityTestCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        with SAMPLES_PATH.open(encoding="utf-8") as handle:
            cls.data = json.load(handle)
        cls.by_id = {sample["id"]: sample for sample in cls.data["samples"]}
        base_loads = {
            load["busId"]: load
            for load in cls.by_id["S0-original"]["request"]["loads"]
        }
        cls.p_input = (
            base_loads["BUS-A"]["pMw"],
            base_loads["BUS-A"]["qMvar"],
            base_loads["BUS-B"]["pMw"],
            base_loads["BUS-B"]["qMvar"],
        )
        cls.ref_module = load_module("issue68_three_reference", REFERENCE_PATH)
        cls.reference = cls.ref_module.reference(*cls.p_input)

    def require_checker(self):
        if not CHECKER_PATH.is_file():
            self.fail(
                "expected red: batch checker entrypoint "
                "tests/simulation-quality/check_quality.py is missing"
            )
        try:
            return load_module("issue68_check_quality", CHECKER_PATH)
        except Exception as exc:
            self.fail(
                "expected red/green: failed to import "
                f"tests/simulation-quality/check_quality.py: {exc!r}"
            )

    def run_cli(self, *args):
        if not CHECKER_PATH.is_file():
            self.fail(
                "expected red: batch checker entrypoint "
                "tests/simulation-quality/check_quality.py is missing"
            )
        env = dict(os.environ)
        env["PYTHONIOENCODING"] = "utf-8"
        command = [sys.executable, "-B", CHECKER_RELATIVE, *args]
        try:
            return subprocess.run(
                command,
                cwd=str(REPO_ROOT),
                env=env,
                capture_output=True,
                encoding="utf-8",
                timeout=60,
            )
        except subprocess.TimeoutExpired:
            self.fail(f"check_quality.py CLI timed out after 60s: {command}")


class SampleTableTests(QualityTestCase):
    def test_schema_ids_and_provenance(self):
        provenance = self.data["provenance"]
        self.assertIn("http-extra.txt:9", provenance["base_response"])
        self.assertIn(
            "three_reference.reference(1, .3, 1.5, .3)", provenance["expected"]
        )
        self.assertEqual(provenance["tolerances"]["voltagePu"], VOLTAGE_TOL)
        self.assertEqual(provenance["tolerances"]["loadingPercent"], LOADING_TOL)

        samples = self.data["samples"]
        self.assertEqual([sample["id"] for sample in samples], SAMPLE_IDS)
        for sid in NORMAL_IDS:
            sample = self.by_id[sid]
            self.assertEqual(sample["kind"], "normal")
            self.assertEqual(sample["expected"], "accept")
            self.assertNotIn("required_findings", sample)
        for sid in MUTATION_IDS:
            sample = self.by_id[sid]
            self.assertEqual(sample["kind"], "mutation")
            self.assertEqual(sample["expected"], "reject")
            self.assertEqual(sample["required_findings"], REQUIRED_FINDINGS[sid])

        for sample in samples:
            with self.subTest(sample=sample["id"]):
                self.assertTrue(sample["changed"].strip())
                self.assertTrue(sample["old_check"].strip())
                request = sample["request"]
                self.assertEqual(set(request), {"caseId", "loads"})
                self.assertEqual(request["caseId"], "three-bus-20kv-v1")
                response = sample["response"]
                self.assertIsInstance(response, dict)
                self.assertEqual(
                    set(response), {"caseId", "converged", "buses", "lines"}
                )
                self.assertEqual(response["caseId"], "three-bus-20kv-v1")
                self.assertIs(response["converged"], True)
                for group, field in (
                    ("buses", "voltagePu"),
                    ("lines", "loadingPercent"),
                ):
                    rows = response[group]
                    self.assertIsInstance(rows, list)
                    for row in rows:
                        self.assertEqual(set(row), {"id", field})
                        self.assertIsInstance(row["id"], str)
                        self.assertIsInstance(row[field], (int, float))
                        self.assertNotIsInstance(row[field], bool)

        self.assertTrue(
            self.by_id["S0-original"]["old_check"].startswith("不覆盖")
        )
        s1_old_check = self.by_id["S1-reordered"]["old_check"]
        self.assertTrue(s1_old_check.startswith("仅请求逆序回归覆盖"))
        self.assertIn("实跑", s1_old_check)
        self.assertIn("不可比", s1_old_check)
        self.assertIn("two-bus", s1_old_check)
        for sid in MUTATION_IDS:
            old_check = self.by_id[sid]["old_check"]
            self.assertIn("不可比", old_check)
            self.assertIn("two-bus", old_check)

    def test_request_order_only_s1_differs(self):
        base = self.by_id["S0-original"]["request"]
        self.assertEqual(
            [load["busId"] for load in base["loads"]], ["BUS-A", "BUS-B"]
        )
        self.assertEqual(self.p_input, P_INPUT)
        self.assertEqual(self.p_input, self.ref_module.SAMPLES["P"])
        self.assertNotEqual(self.p_input[:2], self.p_input[2:])
        s1 = self.by_id["S1-reordered"]["request"]
        self.assertEqual(
            [load["busId"] for load in s1["loads"]], ["BUS-B", "BUS-A"]
        )
        self.assertEqual(
            {l["busId"]: (l["pMw"], l["qMvar"]) for l in s1["loads"]},
            {l["busId"]: (l["pMw"], l["qMvar"]) for l in base["loads"]},
        )
        for sid in MUTATION_IDS:
            self.assertEqual(self.by_id[sid]["request"], base)

    def test_s1_only_reorders_arrays(self):
        base = self.by_id["S0-original"]["response"]
        s1 = self.by_id["S1-reordered"]["response"]
        self.assertEqual(s1["caseId"], base["caseId"])
        self.assertIs(s1["converged"], base["converged"])
        for group in ("buses", "lines"):
            base_ids = [row["id"] for row in base[group]]
            s1_ids = [row["id"] for row in s1[group]]
            self.assertEqual(s1_ids, list(reversed(base_ids)))
            self.assertNotEqual(s1_ids, base_ids)
            self.assertEqual(
                {row["id"]: row for row in s1[group]},
                {row["id"]: row for row in base[group]},
            )

    def test_mutations_only_change_declared_fields(self):
        base = self.by_id["S0-original"]["response"]
        base_buses = {row["id"]: row["voltagePu"] for row in base["buses"]}
        base_lines = {row["id"]: row["loadingPercent"] for row in base["lines"]}

        m1 = self.by_id["M1-swap-voltage"]["response"]
        self.assertEqual(
            (m1["caseId"], m1["converged"]), (base["caseId"], base["converged"])
        )
        self.assertEqual(
            [row["id"] for row in m1["buses"]],
            [row["id"] for row in base["buses"]],
        )
        self.assertEqual(m1["lines"], base["lines"])
        m1_buses = {row["id"]: row["voltagePu"] for row in m1["buses"]}
        self.assertEqual(m1_buses["BUS-SLACK"], base_buses["BUS-SLACK"])
        self.assertEqual(m1_buses["BUS-A"], base_buses["BUS-B"])
        self.assertEqual(m1_buses["BUS-B"], base_buses["BUS-A"])
        self.assertNotEqual(base_buses["BUS-A"], base_buses["BUS-B"])

        m2 = self.by_id["M2-loading-unit"]["response"]
        self.assertEqual(
            (m2["caseId"], m2["converged"]), (base["caseId"], base["converged"])
        )
        self.assertEqual(m2["buses"], base["buses"])
        self.assertEqual(
            [row["id"] for row in m2["lines"]],
            [row["id"] for row in base["lines"]],
        )
        for row in m2["lines"]:
            expected = base_lines[row["id"]] / 100
            self.assertAlmostEqual(row["loadingPercent"], expected, delta=1e-12)
            self.assertNotEqual(row["loadingPercent"], base_lines[row["id"]])

        m3 = self.by_id["M3-duplicate-node"]["response"]
        self.assertEqual(
            (m3["caseId"], m3["converged"]), (base["caseId"], base["converged"])
        )
        self.assertEqual(
            [row["id"] for row in m3["buses"]],
            ["BUS-SLACK", "BUS-A", "BUS-A"],
        )
        self.assertEqual(
            [row["voltagePu"] for row in m3["buses"]],
            [row["voltagePu"] for row in base["buses"]],
        )
        self.assertEqual(m3["lines"], base["lines"])

        m4 = self.by_id["M4-drop-line"]["response"]
        self.assertEqual(
            (m4["caseId"], m4["converged"]), (base["caseId"], base["converged"])
        )
        self.assertEqual(m4["buses"], base["buses"])
        self.assertEqual(
            m4["lines"], [row for row in base["lines"] if row["id"] == "LINE-1"]
        )
        self.assertEqual([row["id"] for row in m4["lines"]], ["LINE-1"])

    def test_reference_preconditions(self):
        reference = self.reference
        self.assertEqual(
            set(reference), {"BUS-SLACK", "BUS-A", "BUS-B", "LINE-1", "LINE-2"}
        )
        self.assertGreater(
            abs(reference["BUS-A"] - reference["BUS-B"]), VOLTAGE_TOL
        )
        for line_id in ("LINE-1", "LINE-2"):
            self.assertNotEqual(reference[line_id], 0.0)
            self.assertGreater(abs(reference[line_id]), LOADING_TOL)

    def test_reference_from_s0_request_matches_p_oracle_and_archive(self):
        self.assertEqual(self.p_input, P_INPUT)
        self.assertNotEqual(self.p_input[:2], self.p_input[2:])
        runtime = self.ref_module.reference(*self.p_input)
        self.assertEqual(runtime, self.reference)
        self.assertEqual(runtime, self.ref_module.reference(1, .3, 1.5, .3))

        archived_lines = ARCHIVE_PATH.read_text(encoding="utf-8").splitlines()
        archived_rows = archived_lines[49:53]  # http-extra.txt:50-53
        self.assertEqual(
            [row.split()[0] for row in archived_rows],
            ["BUS-A", "BUS-B", "LINE-1", "LINE-2"],
        )
        for row in archived_rows:
            key, field, value, diff, tolerance = row.split()
            value, diff, tolerance = float(value), float(diff), float(tolerance)
            with self.subTest(row=key):
                expected_tol = (
                    VOLTAGE_TOL if field == "voltagePu" else LOADING_TOL
                )
                self.assertEqual(tolerance, expected_tol)
                self.assertLessEqual(abs(runtime[key] - value), tolerance)
                self.assertLessEqual(diff, tolerance)

    def test_base_response_is_archived_and_matches_reference(self):
        base = self.by_id["S0-original"]["response"]
        archived_lines = ARCHIVE_PATH.read_text(encoding="utf-8").splitlines()
        response_line = archived_lines[8]  # http-extra.txt:9
        self.assertTrue(response_line.startswith("200 "))
        self.assertEqual(base, json.loads(response_line.split(" ", 1)[1]))
        request_line = archived_lines[47]  # http-extra.txt:48
        self.assertTrue(request_line.startswith("P "))
        self.assertEqual(
            self.by_id["S0-original"]["request"],
            json.loads(request_line.split(" ", 1)[1]),
        )

        reference = self.reference
        buses = {row["id"]: row["voltagePu"] for row in base["buses"]}
        lines = {row["id"]: row["loadingPercent"] for row in base["lines"]}
        self.assertEqual(set(buses), {"BUS-SLACK", "BUS-A", "BUS-B"})
        self.assertEqual(set(lines), {"LINE-1", "LINE-2"})
        for bus_id in ("BUS-SLACK", "BUS-A", "BUS-B"):
            with self.subTest(bus=bus_id):
                self.assertLessEqual(
                    abs(buses[bus_id] - reference[bus_id]), VOLTAGE_TOL
                )
        for line_id in ("LINE-1", "LINE-2"):
            with self.subTest(line=line_id):
                self.assertLessEqual(
                    abs(lines[line_id] - reference[line_id]), LOADING_TOL
                )


class OldCheckTests(QualityTestCase):
    def test_old_deploy_check_is_injectable_but_two_bus_only(self):
        if not OLD_DEPLOY_CHECK_PATH.is_file():
            self.fail("deploy/check_simulation.py is missing")
        old_check = load_module(
            "issue68_old_check_simulation", OLD_DEPLOY_CHECK_PATH
        )
        with self.assertRaises(ValueError):
            old_check.check_result(self.by_id["S0-original"]["response"])
        two_bus = {
            "caseId": "two-bus-20kv-v1",
            "converged": True,
            "buses": [
                {"id": "BUS-LOAD", "voltagePu": 0.9991989968543},
                {"id": "BUS-SLACK", "voltagePu": 1.0},
            ],
            "lines": [{"id": "LINE-1", "loadingPercent": 30.16272930777}],
        }
        self.assertIsNone(old_check.check_result(two_bus))


class ValidateTests(QualityTestCase):
    def test_normal_samples_accepted(self):
        checker = self.require_checker()
        self.assertTrue(callable(checker.validate))
        for sid in NORMAL_IDS:
            with self.subTest(sample=sid):
                response = self.by_id[sid]["response"]
                self.assertEqual(checker.validate(response), [])
                explicit = checker.validate(
                    response,
                    expected=self.reference,
                    voltage_tol=VOLTAGE_TOL,
                    loading_tol=LOADING_TOL,
                )
                self.assertEqual(explicit, [])

    def test_mutations_rejected_and_localized(self):
        checker = self.require_checker()
        for sid in MUTATION_IDS:
            with self.subTest(sample=sid):
                findings = checker.validate(self.by_id[sid]["response"])
                self.assertIsInstance(findings, list)
                self.assertGreater(len(findings), 0, f"{sid} must be rejected")
                for finding in findings:
                    self.assertIsInstance(finding, dict)
                    for key in ("field", "id", "code", "reason"):
                        self.assertIn(key, finding)
                        self.assertIsInstance(finding[key], str)
                    for key in ("field", "code", "reason"):
                        self.assertTrue(
                            finding[key].strip(),
                            f"{sid}: empty {key} in {finding}",
                        )
                observed = {
                    (f["field"], f["id"], f["code"]) for f in findings
                }
                for required in REQUIRED_FINDINGS[sid]:
                    key = (required["field"], required["id"], required["code"])
                    self.assertIn(
                        key, observed, f"{sid} missing required finding {key}"
                    )


class BatchTests(QualityTestCase):
    def test_run_samples_summary(self):
        checker = self.require_checker()
        summary = checker.run_samples(self.data["samples"])
        self.assertIsInstance(summary, dict)
        results = summary["results"]
        self.assertEqual([result["id"] for result in results], SAMPLE_IDS)
        counts = summary["counts"]
        self.assertEqual(counts["fault_detected"], 4)
        self.assertEqual(counts["fault_total"], 4)
        self.assertEqual(counts["false_rejects"], 0)
        self.assertEqual(counts["normal_total"], 2)
        self.assertEqual(counts["localized"], 4)
        self.assertEqual(counts["localized_total"], 4)
        self.assertEqual(counts["mismatches"], 0)
        for result in results:
            sid = result["id"]
            with self.subTest(sample=sid):
                for key in (
                    "id",
                    "expected",
                    "actual",
                    "match",
                    "findings",
                    "old_check",
                ):
                    self.assertIn(key, result)
                self.assertEqual(result["expected"], self.by_id[sid]["expected"])
                self.assertEqual(result["old_check"], self.by_id[sid]["old_check"])
                self.assertIsInstance(result["findings"], list)
                self.assertIs(result["match"], True)
                if sid in NORMAL_IDS:
                    self.assertEqual(result["actual"], "accept")
                    self.assertEqual(result["findings"], [])
                else:
                    self.assertEqual(result["actual"], "reject")
                    self.assertGreater(len(result["findings"]), 0)

    def test_run_samples_continues_after_mismatch(self):
        checker = self.require_checker()
        samples = copy.deepcopy(self.data["samples"])
        for sample in samples:
            if sample["id"] == "M1-swap-voltage":
                sample["expected"] = "accept"
        summary = checker.run_samples(samples)
        self.assertEqual([result["id"] for result in summary["results"]], SAMPLE_IDS)
        self.assertEqual(summary["counts"]["mismatches"], 1)
        results = {result["id"]: result for result in summary["results"]}
        self.assertIs(results["M1-swap-voltage"]["match"], False)
        self.assertEqual(results["M1-swap-voltage"]["actual"], "reject")
        for sid in SAMPLE_IDS:
            if sid != "M1-swap-voltage":
                self.assertIs(results[sid]["match"], True)

    def test_run_samples_isolates_validate_exception(self):
        checker = self.require_checker()
        samples = copy.deepcopy(self.data["samples"])
        failing_response = samples[SAMPLE_IDS.index("M1-swap-voltage")]["response"]
        real_validate = checker.validate

        def flaky_validate(response, *args, **kwargs):
            if response is failing_response:
                raise RuntimeError("injected validate failure")
            return real_validate(response, *args, **kwargs)

        with mock.patch.object(checker, "validate", side_effect=flaky_validate):
            summary = checker.run_samples(samples)

        self.assertEqual([result["id"] for result in summary["results"]], SAMPLE_IDS)
        results = {result["id"]: result for result in summary["results"]}
        failed = results["M1-swap-voltage"]
        self.assertEqual(failed["actual"], "error")
        self.assertEqual(failed["expected"], "reject")
        self.assertIs(failed["match"], False)
        for sid in SAMPLE_IDS:
            if sid == "M1-swap-voltage":
                continue
            with self.subTest(sample=sid):
                self.assertEqual(
                    results[sid]["actual"], self.by_id[sid]["expected"]
                )
                self.assertIs(results[sid]["match"], True)
        self.assertEqual(summary["counts"]["mismatches"], 1)


class CliTests(QualityTestCase):
    def test_default_run(self):
        proc = self.run_cli()
        output = proc.stdout
        print("\n--- batch checker stdout ---\n" + output, flush=True)
        self.assertEqual(
            proc.returncode,
            0,
            msg=(
                f"CLI exited {proc.returncode}\nstdout:\n{output}\n"
                f"stderr:\n{proc.stderr}"
            ),
        )
        for sid in SAMPLE_IDS:
            self.assertIn(sid, output)
        self.assertGreaterEqual(output.count("不可比"), 4)
        for token in (
            "故障检出: 4/4",
            "正常误报: 0/2",
            "可定位: 4/4",
            "旧检查: 不可比",
        ):
            self.assertIn(token, output)
        self.assertNotIn("旧检查: 0/4", output)

    def test_single_failure_does_not_abort(self):
        data = copy.deepcopy(self.data)
        for sample in data["samples"]:
            if sample["id"] == "M1-swap-voltage":
                sample["expected"] = "accept"
        data["samples"].append(
            {
                "id": "X-malformed",
                "kind": "mutation",
                "request": copy.deepcopy(data["samples"][0]["request"]),
                "changed": "畸形响应（非对象），仅验证单个样本异常不中止其余样本",
                "expected": "accept",
                "old_check": "不可比（合成畸形样本，仅验证批处理隔离）",
                "response": None,
                "required_findings": [],
            }
        )
        fd, name = tempfile.mkstemp(
            prefix="q68_", suffix=".json", dir=str(SUITE_DIR)
        )
        path = Path(name)
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as handle:
                json.dump(data, handle, ensure_ascii=False, indent=2)
            proc = self.run_cli("--samples", str(path))
        finally:
            path.unlink(missing_ok=True)
        output = proc.stdout
        print("\n--- tampered batch checker stdout ---\n" + output, flush=True)
        self.assertEqual(
            proc.returncode,
            1,
            msg=(
                f"CLI exited {proc.returncode}\nstdout:\n{output}\n"
                f"stderr:\n{proc.stderr}"
            ),
        )
        for sid in [*SAMPLE_IDS, "X-malformed"]:
            self.assertIn(sid, output)
        for token in ("故障检出:", "正常误报:", "可定位:", "旧检查: 不可比"):
            self.assertIn(token, output)


if __name__ == "__main__":
    unittest.main()
