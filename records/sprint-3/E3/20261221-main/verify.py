"""Verify the merged delivery using Git blob bytes, without a service or checkout."""
import hashlib
import json
from pathlib import PurePosixPath
import re
import subprocess
import sys

SNAPSHOT = "e8eed90c7f3fc3680271df7a23b45fbbacd9bd93"
S3 = "records/sprint-3/"
EARLY = S3 + "B3/20261219-sprint3/"
OFFICIAL = S3 + "B3/20261220-official-s1/"
PRE = S3 + "E3/20261220-preflight/"
SESSIONS = S3 + "S3/20261219/sessions/"


def git(*args):
    return subprocess.check_output(["git", *args])


def blob(rev, path):
    return git("cat-file", "blob", f"{rev}:{path}")


def verify(rev):
    if not re.fullmatch("[a-f0-9]{40}", rev):
        raise ValueError("Pass a full commit SHA")
    print("commit", git("rev-parse", rev + "^{commit}").decode().strip())
    for root in ("app", "deploy", "tests"):
        print(root, git("rev-parse", rev + ":" + root).decode().strip())

    manifests = [
        ("B3 early", EARLY + "SHA256SUMS.txt", EARLY, 43),
        ("B3 official", OFFICIAL + "SHA256SUMS.txt", OFFICIAL, 16),
        ("S3 source", OFFICIAL + "official-s1-source.sha256", "", 5),
        ("U3 DSH", S3 + "U3/dsh/SHA256SUMS", S3 + "U3/dsh/", 12),
        ("E2 Git", PRE + "E2-git-SHA256SUMS.txt",
         "records/sprint-2/E2/20261219-nonfunctional/", 4),
    ]
    for date, count in [("20261220-preflight", 7), ("20261220-integration", 5),
                        ("20261221-archive", 3)]:
        folder = S3 + "E3/" + date + "/"
        manifests.append((date, folder + "SHA256SUMS.txt", folder, count))

    failed = False
    for label, manifest, prefix, count in manifests:
        rows = blob(rev, manifest).decode("utf-8-sig").splitlines()
        names = set()
        matched = 0
        for row in rows:
            expected, name = row.split(None, 1)
            if name in names or ".." in PurePosixPath(name).parts or name.startswith("/"):
                raise ValueError("Invalid manifest path in " + label)
            names.add(name)
            if hashlib.sha256(blob(rev, prefix + name)).hexdigest() == expected:
                matched += 1
            else:
                print("mismatch", prefix + name)
        if prefix == EARLY:
            tracked = git("ls-tree", "-r", "--name-only", rev + ":" + EARLY[:-1])
            if names != set(tracked.decode().splitlines()) - {"SHA256SUMS.txt"}:
                raise ValueError("B3 tracked paths differ from manifest")
        print(label, f"{matched}/{len(rows)}", "expected", count)
        failed |= matched != len(rows) or len(rows) != count

    sessions = json.loads(blob(rev, SESSIONS + "index.json"))
    files = {entry["name"] for entry in sessions}
    tracked = git("ls-tree", "-r", "--name-only", rev + ":" + SESSIONS[:-1])
    if (len(sessions) != 4 or len(files) != 4 or
            files != {name for name in tracked.decode().splitlines() if name.endswith(".md")}):
        raise ValueError("S3 session set differs from index")
    matched = 0
    for entry in sessions:
        name = entry["name"]
        digest = hashlib.sha256(blob(rev, SESSIONS + name)).hexdigest()
        if digest == entry["sha256"]:
            matched += 1
        else:
            print("S3 session mismatch", name, digest)
    print("S3 sessions", f"{matched}/4")
    return 1 if failed or matched != 4 else 0


if __name__ == "__main__":
    if len(sys.argv) > 2:
        raise SystemExit("Usage: verify.py [full-commit-sha]")
    raise SystemExit(verify(sys.argv[1] if len(sys.argv) == 2 else SNAPSHOT))
