"""Verify four S3 session exports using committed Git blobs, never checkout bytes."""
import hashlib
import json
import subprocess
import sys

ROOT = "records/sprint-3/S3/20261219/sessions/"
rev = sys.argv[1] if len(sys.argv) > 1 else "HEAD"


def read(name):
    return subprocess.check_output(["git", "show", rev + ":" + ROOT + name])


rows = json.loads(read("index.json"))
if len(rows) != 4 or len({row["name"] for row in rows}) != 4:
    sys.exit("Expected four distinct files")
ok = 0
for row in rows:
    actual = hashlib.sha256(read(row["name"])).hexdigest()
    match = actual == row["sha256"]
    ok += match
    print("PASS" if match else "FAIL", row["name"], actual)
print(ok, "/ 4")
sys.exit(0 if ok == 4 else 1)
