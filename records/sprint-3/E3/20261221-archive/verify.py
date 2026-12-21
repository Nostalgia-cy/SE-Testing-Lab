"""Read the pinned Git objects without executing code from the PRs."""
from collections import Counter
import csv
from hashlib import sha256
import io
import json
import subprocess

MAIN = "383de9c000186312d65e7cfc348c9cc9a7a966bb"
E3 = "d9ad432a97c6baf7668837207cfdc656088263ab"
T2 = "2da00ec5e85db2cc912efe17260424304b344fdb"
B3 = "f10ea9508d28559f27040ddefe4df83dffa14138"
EARLY = "records/sprint-3/B3/20261219-sprint3/"
T = "records/sprint-2/T2/"
X = T + "dsh/X-20261220/"


def git(*args):
    return subprocess.check_output(["git", *args])


def blob(rev, path):
    return git("cat-file", "blob", rev + ":" + path)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def check_b3():
    name = "SHA256SUMS.txt"
    target = EARLY + name
    changed = git("diff", "--name-only", MAIN, B3).decode().splitlines()
    require(changed == [target], "unexpected changes in #58")
    old = blob(MAIN, target).splitlines(keepends=True)
    new = blob(B3, target).splitlines(keepends=True)
    tracked = set(git("ls-tree", "-r", "--name-only", B3 + ":" + EARLY[:-1])
                  .decode().splitlines()) - {name}
    removed = [line for line in old if line.split(None, 1)[1].startswith(b"__pycache__/")]
    require(len(removed) == 3 and all(r.strip().endswith(b".pyc") for r in removed)
            and [line for line in old if line not in removed] == new, "unexpected edits")
    hashes = {}
    for line in new:
        expected, path = line.decode().strip().split(None, 1)
        require(path not in hashes, "duplicate " + path)
        hashes[path] = expected
    require(len(hashes) == 43 and set(hashes) == tracked, "coverage mismatch")
    for path, digest in hashes.items():
        require(sha256(blob(B3, EARLY + path)).hexdigest() == digest, path)
    print("B3", B3, "only manifest changed; order and retained lines identical")
    print("main", MAIN, "43/46; excluded", [r.decode().split()[1] for r in removed])
    print("#58 43/43 matched, missing=0 extra=0 duplicates=0")


def check_t2():
    results = json.loads(blob(T2, T + "results.json"))
    require(len(results) == len({r["id"] for r in results}) == 8, "case IDs")
    print("T2", T2, dict(Counter(r["status"] for r in results)))
    for r in results:
        for path in r["evidence"]:
            require(blob(T2, T + path), "empty evidence")
    table = blob(T2, X + "cases/x-results.csv").decode("utf-8-sig")
    rows = list(csv.DictReader(io.StringIO(table)))
    print("X table", [(r["用例ID"], r["执行状态"]) for r in rows])
    sessions = json.loads(blob(T2, X + "sessions/index.json"))["sessions"]
    roles = {s["role"] for s in sessions}
    require(len(sessions) == 4 and roles == {"project-manager", "requirements",
                                            "developer", "tester"}, "role list")
    for s in sessions:
        data = blob(T2, X + "sessions/" + s["export"])
        require(data, "empty export")
        print(s["role"], "Git bytes", len(data), "matches bytes", len(data) == s["bytes"],
              "matches sourceSha256", sha256(data).hexdigest() == s["sourceSha256"])
    print("8/8 in Sprint 2 index", "8/8" in blob(T2, "records/sprint-2/README.md").decode())
    print("T2 source hashes are reported separately from export existence.")


def combination(a, b):
    proc = subprocess.run(["git", "merge-tree", "--write-tree", a, b],
                          stdout=subprocess.PIPE, text=True, encoding="utf-8")
    require(proc.returncode in (0, 1), "merge simulation failed")
    print("merge", a[:7], b[:7], "exit", proc.returncode)
    if proc.returncode:
        for line in proc.stdout.splitlines():
            if line.startswith("CONFLICT"):
                print(line)


if __name__ == "__main__":
    check_b3()
    check_t2()
    combination(MAIN, T2)
    combination(E3, T2)
    combination(E3, B3)
