"""After private review, normalize an original four-session export before git add."""
import hashlib
import json
from pathlib import Path
import sys

folder = Path(sys.argv[1])
index = folder / "index.json"
rows = json.loads(index.read_bytes())
if len(rows) != 4 or len({r["id"] for r in rows}) != 4:
    sys.exit("Require four distinct session IDs")
outputs = {}
for row in rows:
    name = row["name"]
    if name != row["id"] + ".md" or Path(name).name != name:
        sys.exit("Unexpected session filename")
    path = folder / name
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != row["sha256"]:
        sys.exit("Original export does not match index: " + name)
    data = raw.decode("utf-8").replace("\r\n", "\n").encode("utf-8")
    outputs[path] = data
    row["sha256"] = hashlib.sha256(data).hexdigest()
for path, data in outputs.items():
    path.write_bytes(data)
index.write_bytes((json.dumps(rows, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
