"""Offline Git-object checks for the 20 Dec integration candidate."""
from hashlib import sha256
import json
import subprocess

MAIN = "383de9c000186312d65e7cfc348c9cc9a7a966bb"
UI = "9810b3e01b516b83564dc1073c54cbe4b03b8f54"
PATCH = "eac6e32d859e363e1e6454f92803c5fb8663499b"
E2 = "records/sprint-2/E2/20261219-nonfunctional/"
E3 = "records/sprint-3/E3/20261220-preflight/"
B3 = "records/sprint-3/B3/20261220-official-s1/"
S3 = "records/sprint-3/S3/20261219/sessions/"
U3 = "records/sprint-3/U3/dsh/"


def read(rev, path):
    return subprocess.check_output(["git", "cat-file", "blob", f"{rev}:{path}"])


def manifest(rev, path):
    lines = read(rev, path).decode("utf-8-sig").splitlines()
    return [(name, digest) for digest, name in (s.split(None, 1) for s in lines if s)]


def verify(label, rev, folder, entries):
    if not entries or len({name for name, _ in entries}) != len(entries):
        raise ValueError(label)
    matched = 0
    for name, expected in entries:
        raw = read(rev, folder + name)
        actual = sha256(raw).hexdigest()
        if actual == expected:
            matched += 1
        else:
            print(label, "different", name, actual)
    print(label, f"{matched}/{len(entries)}")
    return matched == len(entries)


def merge(left, right):
    proc = subprocess.run(["git", "merge-tree", "--write-tree", left, right],
                          stdout=subprocess.PIPE, text=True, encoding="utf-8")
    if proc.returncode == 0:
        print("merge tree", left, right, proc.stdout.strip())
        return True
    if proc.returncode != 1:
        proc.check_returncode()
    print("merge conflict", left, right)
    for line in proc.stdout.splitlines():
        if line.startswith("CONFLICT"):
            print(line)
    return False


def main():
    primary = merge(MAIN, UI)
    alternative = merge(PATCH, UI)
    print("main+#53", primary, "#48+#53", alternative)
    s3 = json.loads(read(MAIN, S3 + "index.json"))
    u3 = json.loads(read(UI, U3 + "reviewed-source.json"))
    print("U3 review snapshot", u3["commit"])
    checks = [
        verify("E2 Git", MAIN, E2, manifest(MAIN, E3 + "E2-git-SHA256SUMS.txt")),
        verify("E3 first", MAIN, E3, manifest(MAIN, E3 + "SHA256SUMS.txt")),
        verify("B3 official", MAIN, B3, manifest(MAIN, B3 + "SHA256SUMS.txt")),
        verify("S3 source", MAIN, "", manifest(MAIN, B3 + "official-s1-source.sha256")),
        verify("S3 sessions", MAIN, S3, [(r["name"], r["sha256"]) for r in s3]),
        verify("U3 DSH", UI, U3, manifest(UI, U3 + "SHA256SUMS")),
        verify("U3 reviewed", u3["commit"], "", list(u3["sha256ByPath"].items())),
    ]
    rec = json.loads(read(MAIN, E2 + "evidence/resilience.json"))["rec01"]
    print("REC-01 status", [(p["httpStatus"], p["errorCode"]) for p in rec["faultProbes"]])
    print("REC-01 history", rec["historyBefore"], rec["duringOutage"]["historyTotalDuringOutage"])
    print("REC-01 failureHistoryValid present", "failureHistoryValid" in rec)
    if not (primary and all(checks)):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
