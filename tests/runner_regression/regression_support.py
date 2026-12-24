"""Shared helpers for the offline RUNNER-REG-01 regression-mode tests.

Every test drives the target runner only through its CLI, with a throwaway
workspace and evidence directory created under tempfile.TemporaryDirectory.
Nothing in the repository is written by the test logic.
"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RUNNER = Path(__file__).resolve().parents[2] / "agent-team" / "evidence_runner.py"

MODE_TDD_LINE = "Mode: tdd"
MODE_REGRESSION_LINE = "Mode: regression (explicit regression gate; not TDD)"
ROLES = ("requirements", "developer", "tester")

SAMPLE_TEST = (
    "import unittest\n\n\n"
    "class SampleTest(unittest.TestCase):\n"
    "    def test_ok(self):\n"
    "        self.assertTrue(True)\n"
)

# Frozen command for regression: records its cwd in the workspace and prints a
# sentinel that the evidence stdout file must contain.
PASS_REGRESSION_COMMAND = [
    sys.executable,
    "-c",
    "from pathlib import Path; import os; "
    "Path('regression_ran.txt').write_text(os.getcwd(), encoding='utf-8'); "
    "print('REGRESSION-EXECUTED')",
]

# Frozen command for TDD: fails until the workspace marker exists.
TDD_GATE_COMMAND = [
    sys.executable,
    "-c",
    "import pathlib, sys; sys.exit(0 if pathlib.Path('impl.flag').exists() else 1)",
]

SLEEP_COMMAND = [sys.executable, "-c", "import time; time.sleep(5)"]


def exit_command(code):
    return [sys.executable, "-c", "import sys; sys.exit(%d)" % code]


class RunnerCase(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="runner-reg-")
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.workspace = self.tmp / "workspace"
        self.evidence = self.tmp / "evidence"
        (self.workspace / "tests").mkdir(parents=True)

    # ------------------------------------------------------------------ CLI
    def run_cli(self, *args, expect_rc=None, timeout=90):
        argv = [sys.executable, str(RUNNER)] + [str(a) for a in args]
        proc = subprocess.run(
            argv,
            cwd=self.tmp,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
        )
        if expect_rc is not None and proc.returncode != expect_rc:
            self.fail(
                "runner CLI returned rc=%r, expected %r for: %s\n"
                "--- stdout ---\n%s\n--- stderr ---\n%s"
                % (proc.returncode, expect_rc, " ".join(argv[2:]), proc.stdout, proc.stderr)
            )
        return proc

    def _ev(self, evidence):
        return str(Path(evidence) if evidence else self.evidence)

    # ------------------------------------------------------------- fixtures
    def sample_test(self, name="test_sample.py", content=SAMPLE_TEST, workspace=None):
        target = (Path(workspace) if workspace else self.workspace) / "tests" / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        return target

    def init_run(self, *, mode=None, command=None, timeout=10, tests="tests",
                 evidence=None, workspace=None, sample_test=True, expect_rc=0):
        ws = Path(workspace) if workspace else self.workspace
        ev = Path(evidence) if evidence else self.evidence
        if sample_test and not any((ws / tests).glob("*")):
            self.sample_test(workspace=ws)
        args = ["init", "--evidence", ev, "--workspace", ws, "--tests", tests,
                "--timeout", timeout]
        if mode is not None:
            args += ["--mode", mode]
        args += ["--command", *(command if command is not None else TDD_GATE_COMMAND)]
        return self.run_cli(*args, expect_rc=expect_rc)

    def init_tdd(self, command=None, **kwargs):
        return self.init_run(command=command if command is not None else TDD_GATE_COMMAND,
                             **kwargs)

    def init_regression(self, command=None, **kwargs):
        return self.init_run(
            mode="regression",
            command=command if command is not None else PASS_REGRESSION_COMMAND,
            **kwargs
        )

    # -------------------------------------------------------------- actions
    def requirements(self, evidence=None, note="requirements reviewed and approved", expect_rc=0):
        return self.run_cli("requirements", "--evidence", self._ev(evidence),
                            "--note", note, expect_rc=expect_rc)

    def red(self, evidence=None, expect_rc=0):
        return self.run_cli("red", "--evidence", self._ev(evidence), expect_rc=expect_rc)

    def confirm_red(self, evidence=None, note="red evidence reviewed", expect_rc=0):
        return self.run_cli("confirm-red", "--evidence", self._ev(evidence),
                            "--note", note, expect_rc=expect_rc)

    def green(self, evidence=None, expect_rc=0):
        return self.run_cli("green", "--evidence", self._ev(evidence), expect_rc=expect_rc)

    def retry(self, evidence=None, note="repair round requested", expect_rc=0):
        return self.run_cli("retry", "--evidence", self._ev(evidence),
                            "--note", note, expect_rc=expect_rc)

    def regression(self, evidence=None, expect_rc=0):
        return self.run_cli("regression", "--evidence", self._ev(evidence), expect_rc=expect_rc)

    def report(self, evidence=None, expect_rc=0):
        return self.run_cli("report", "--evidence", self._ev(evidence), expect_rc=expect_rc)

    def status(self, evidence=None, expect_rc=0):
        return self.run_cli("status", "--evidence", self._ev(evidence), expect_rc=expect_rc)

    def finalize(self, evidence=None, expect_rc=0):
        return self.run_cli("finalize", "--evidence", self._ev(evidence), expect_rc=expect_rc)

    def make_artifact(self, role, workspace=None, content=None):
        artifact = (Path(workspace) if workspace else self.workspace) / "artifacts" / (
            "%s-deliverable.md" % role)
        artifact.parent.mkdir(parents=True, exist_ok=True)
        artifact.write_text(
            content if content is not None else "# %s deliverable\n\nfinal body\n" % role,
            encoding="utf-8",
        )
        return artifact

    def make_manifest(self, role, files):
        manifest = self.tmp / "manifests" / ("%s.json" % role)
        manifest.parent.mkdir(parents=True, exist_ok=True)
        manifest.write_text(json.dumps([str(Path(f).resolve()) for f in files]), encoding="utf-8")
        return manifest

    def deliver(self, role, files=None, workspace=None, evidence=None, expect_rc=0):
        ws = Path(workspace) if workspace else self.workspace
        if files is None:
            files = [self.make_artifact(role, workspace=ws)]
        manifest = self.make_manifest(role, files)
        return self.run_cli("deliver", "--evidence", self._ev(evidence), "--role", role,
                            "--file", manifest, expect_rc=expect_rc)

    # ------------------------------------------------------------- observers
    def read_state(self, evidence=None):
        return json.loads((Path(self._ev(evidence)) / "state.json").read_text(encoding="utf-8"))

    def write_state(self, state, evidence=None):
        (Path(self._ev(evidence)) / "state.json").write_text(
            json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")

    def events(self, evidence=None):
        path = Path(self._ev(evidence)) / "events.jsonl"
        if not path.exists():
            return []
        return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()
                if line.strip()]

    def exec_events(self, evidence=None, phase=None):
        result = [e for e in self.events(evidence) if e.get("kind") == "test"]
        if phase is not None:
            result = [e for e in result if e.get("phase") == phase]
        return result

    def rejection_count(self, evidence=None):
        return sum(1 for e in self.events(evidence) if e.get("kind") == "rejection")

    def report_lines(self, evidence=None):
        return (Path(self._ev(evidence)) / "report.md").read_text(encoding="utf-8").splitlines()

    def assert_state_unchanged(self, before, evidence=None):
        self.assertEqual(self.read_state(evidence), before)


if __name__ == "__main__":
    unittest.main()
