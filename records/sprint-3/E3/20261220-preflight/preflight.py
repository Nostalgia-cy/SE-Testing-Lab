"""Recheck the 20 Dec inputs offline from a Git object store. No service startup."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile

BASE = "2e1db8db4bae8c87e8a92ba9dd0df87151ba8055"
PINS = {
    49: "86a22fc8cf148939741ec5d331f4d6cca9bdda4e",
    44: "581b1a58a51936abee35792ac52a1eefe2e021ac",
    50: "362b80a9835d71e9758d5149b92464ae2bf6ab04",
    48: "eac6e32d859e363e1e6454f92803c5fb8663499b",
}
SIM = "app/deliverable/productservices/simulation/"
DATA = "app/deliverable/core/src/application/src/main/data/"
B3 = "records/sprint-3/B3/20261220-official-s1/"
S3 = "records/sprint-3/S3/20261219/sessions/"
E2 = "records/sprint-2/E2/20261219-nonfunctional/"


def git(*args):
    return subprocess.check_output(["git", *args])


def blob(n, path):
    return git("cat-file", "blob", f"{PINS[n]}:{path}")


def require(value, message):
    if not value:
        raise ValueError(message)


def check_files(n, prefix, pairs):
    # Compare committed bytes, independent of local CRLF conversion.
    matched, missing, changed = 0, [], []
    for expected, name in pairs:
        path = prefix + name
        if not git("ls-tree", PINS[n], "--", path):
            missing.append(name)
            continue
        raw = blob(n, path)
        digest = hashlib.sha256(raw).hexdigest()
        if digest == expected:
            matched += 1
        else:
            changed.append(name)
            crlf = raw.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
            print("different", name, "git_sha256", digest,
                  "matches_after_CRLF", hashlib.sha256(crlf).hexdigest() == expected)
    print(prefix or "official-s1-source vs #50", "matched", matched, "missing", missing, "changed", changed)
    return matched > 0 and not missing and not changed


def manifest(n, path, source, prefix):
    rows = blob(n, path).decode("utf-8-sig").splitlines()
    return check_files(source, prefix, [r.split(None, 1) for r in rows if r.strip()])


def compose():
    # Only pinned Compose inputs and an empty test env file enter the sandbox.
    env = os.environ.copy()
    env.pop("SC_SIMULATION_CONTEXT", None)
    tag = "se-testing-lab/simulation:e3-" + PINS[50][:12]
    env.update(SC_CONSOLE_VOLUME="e3-console-preflight", SC_SIMULATION_IMAGE=tag)
    with tempfile.TemporaryDirectory() as folder:
        deploy = Path(folder) / "deploy"
        (deploy / ".local").mkdir(parents=True)
        (deploy / ".local/core.env").touch()
        (Path(folder) / SIM).mkdir(parents=True)
        cmd = ["docker", "compose", "-p", "e3-preflight", "--profile", "setup"]
        for part in ("core", "simulation", "snapshot"):
            name = f"compose.{part}.yml"
            (deploy / name).write_bytes(blob(49, "deploy/" + name))
            cmd.extend(["-f", name])
        cfg = json.loads(subprocess.check_output(
            cmd + ["config", "--format", "json"], cwd=deploy, env=env))
        services = cfg["services"]
        sim, core, console = (services[k] for k in ("simulation", "core", "console"))
        require(not sim.get("ports") and sim["image"] == tag, "simulation publication/tag")
        require(Path(sim["build"]["context"]).resolve() == (Path(folder) / SIM).resolve(),
                "simulation build path")
        require(set(sim["networks"]) == {"infra"} and "infra" in core["networks"], "infra")
        require("--install.data_dir=/workspace/" + DATA[4:].rstrip("/") in
                " ".join(core["command"]), "migration directory")
        require(console["environment"]["VITE_GLOB_API_URL"] == "/api" and
                console["environment"]["VITE_XY_TARGET"] == "http://core:28280", "proxy")
        require(any(v.get("source") == "console-snapshot" and v["target"] == "/console"
                    for v in console["volumes"]), "snapshot mount")
        for service, port in ((core, "28280"), (console, "28100")):
            require([(p["host_ip"], str(p["published"])) for p in service["ports"]]
                    == [("127.0.0.1", port)], "unexpected host binding")
        print("compose", sorted(services), core["image"], tag, "ports 28280/28100 loopback")
        print("external", cfg["networks"]["infra"]["name"], cfg["volumes"]["backend-source"]["name"])


def main():
    print("base", BASE)
    seen = set()
    for n, sha in PINS.items():
        require(git("merge-base", BASE, sha).decode().strip() == BASE, f"diverged #{n}")
        paths = set(git("diff", "--no-renames", "--name-only", "-z", BASE, sha).split(b"\0")) - {b""}
        require(not seen.intersection(paths), f"overlapping changes in #{n}")
        seen.update(paths)
        print(f"#{n}", sha, "paths", len(paths))
    print("distinct paths", len(seen))
    for n, path in [(50, SIM + name) for name in ("Dockerfile", "requirements.txt", "case.py", "service.py")] + [
            (44, DATA + "upgrade/lts/4.4.3.0/schema_update.sql"),
            (44, "app/deliverable/core/src/dao/src/main/resources/sql/schema-entities.sql"),
            (49, "deploy/compose.core.yml"), (49, "deploy/compose.simulation.yml"),
            (49, "deploy/compose.snapshot.yml"), (49, "deploy/Dockerfile.build")]:
        print(hashlib.sha256(blob(n, path)).hexdigest(), path)
    require(b"loads_json" in blob(44, DATA + "upgrade/lts/4.4.3.0/schema_update.sql")
            and b"loads_json" in blob(44, "app/deliverable/core/src/dao/src/main/resources/sql/schema-entities.sql"),
            "missing loads_json")
    require(b"USER 10001:10001" in blob(50, SIM + "Dockerfile"), "simulation user")
    compose()
    print("configuration preflight PASS; checking archive bytes separately")
    checks = [
        manifest(49, E2 + "evidence/SHA256SUMS.txt", 49, E2),
        manifest(44, B3 + "SHA256SUMS.txt", 44, B3),
        manifest(44, B3 + "official-s1-source.sha256", 50, ""),
        check_files(50, S3, [(row["sha256"], row["name"])
                             for row in json.loads(blob(50, S3 + "index.json"))]),
    ]
    early = "records/sprint-3/B3/20261219-sprint3/"
    print("earlier B3 archive (tracked separately)")
    earlier = manifest(44, early + "SHA256SUMS.txt", 44, early)
    if not all(checks) or not earlier:
        print("archive check INCOMPLETE")
        raise SystemExit(1)
    print("archive check PASS")


if __name__ == "__main__":
    main()
