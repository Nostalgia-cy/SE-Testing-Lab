"""SEC-02: read committed evidence and check local Git exclusions. No network."""
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys

PROBES = (
    "deploy/.local/core.env", "deploy/.local/test-accounts.json",
    "deploy/.local/maven-settings.xml", "app/script/xaccount",
    "records/sprint-2/E2/example/raw/stdout.txt", "agent-team/.runtime/session.json",
)
SCOPE = ("deploy/", "records/", ".github/workflows/", "tests/nonfunctional-plan.md")
RULES = {
    "private-key": r"-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY-----",
    "service-token": r"\b(?:gh[pousr]_[a-zA-Z0-9]{30,}|github_pat_[\w]{30,}|sk-[\w-]{24,})",
    "jwt": r"\beyJ[\w-]{8,}\.[\w-]{8,}\.[\w-]{8,}",
    "bearer": r"(?i)\bbearer\s+[a-z0-9._~+/=-]{12,}",
    "url-credential": r"(?i)https?://[^\s/@:]+:[^\s/@]+@",
    "assignment": (r"""(?i)\b(?:password|passwd|api[_-]?key|access[_-]?token|refresh[_-]?token|"""
                   r"""[\w-]+_(?:password|secret|api_key)|token|secret)\b["']?\s*[:=]\s*["']?"""
                   r"""[a-z0-9_~!@%+./=-]{8,}"""),
}
PATTERNS = {key: re.compile(value) for key, value in RULES.items()}


def kinds(line):
    return [label for label, pattern in PATTERNS.items() if pattern.search(line)]


def private_path(name):
    return (name == "app/script/xaccount" or name.startswith(("deploy/.local/", "agent-team/.runtime/"))
            or (name.startswith("records/") and "raw" in PurePosixPath(name).parts))


def review(root):
    def git(*args, data=None):
        return subprocess.run(["git", *args], cwd=root, input=data, capture_output=True,
                              check=True).stdout

    rev = git("rev-parse", "--verify", "HEAD").decode().strip()
    print("snapshot", rev)
    problems = checked = ignored = 0
    for path in PROBES:
        result = subprocess.run(["git", "check-ignore", "-v", "--no-index", "--", path],
                                cwd=root, capture_output=True)
        rule = result.stdout.partition(b"\t")[0].split(b":", 2)
        if (result.returncode == 0 and len(rule) == 3 and rule[0] == b".gitignore"
                and not rule[2].startswith(b"!")):
            ignored += 1
        else:
            print("review exclusion", path)
            problems += 1
    print(f"working tree exclusions {ignored}/{len(PROBES)}")
    selected = []
    for entry in git("ls-tree", "-rz", rev).split(b"\0"):
        if not entry:
            continue
        meta, raw_path = entry.split(b"\t", 1)
        mode, object_type, oid = meta.split()
        name = raw_path.decode("utf-8")
        if private_path(name):
            print("tracked local file", ascii(name))
            problems += 1
        elif name.startswith(SCOPE):
            if object_type != b"blob" or mode not in (b"100644", b"100755"):
                print("unsupported entry", ascii(name))
                problems += 1
            else:
                selected.append((name, oid))

    # Read Git objects in small batches so a local checkout need not contain every file.
    for start in range(0, len(selected), 16):
        group = selected[start:start + 16]
        content = git("cat-file", "--batch", data=b"".join(oid + b"\n" for _, oid in group))
        for name, oid in group:
            header, _, content = content.partition(b"\n")
            actual, kind, size = header.split()
            n = int(size)
            if actual != oid or kind != b"blob" or content[n:n+1] != b"\n":
                raise ValueError("Incomplete Git object")
            blob, content = content[:n], content[n+1:]
            try:
                text = blob.decode("utf-8-sig")
            except UnicodeDecodeError:
                text = None
            if text is None or "\0" in text:
                print("manual review required", ascii(name))
                problems += 1
                continue
            checked += 1
            for number, line in enumerate(text.splitlines(), 1):
                for label in kinds(line):
                    print(f"{name}:{number} {label}")
                    problems += 1
    if not checked:
        print("empty scope")
        problems += 1
    print(f"checked_text={checked} review_items={problems}")
    return int(problems > 0)


if __name__ == "__main__":
    try:
        sys.exit(review(Path.cwd()))
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        print("incomplete review", type(exc).__name__)
        sys.exit(2)
