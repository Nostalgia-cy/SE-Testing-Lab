"""Capture the three upstream static suites without treating skips as business tests."""
import argparse
import datetime
import hashlib
import json
import platform
import re
import subprocess
import sys
from pathlib import Path


def classify(code, error, report):
    if error:
        return '阻塞'
    if code != 0:
        return '失败'
    counts = re.findall(rb'^Ran (\d+) tests? in ', report, re.MULTILINE)
    if len(counts) != 1 or not re.search(rb'^OK(?: \(.*\))?\s*\Z', report, re.MULTILINE):
        return '阻塞'
    if not int(counts[0]) or re.search(rb'\bskipped\b', report, re.I):
        return '未执行'
    return '通过'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', choices=['meterials/code', 'app'], required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[2]
    commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=root, text=True).strip()
    # Refuse to overwrite any earlier execution, even when its result failed.
    args.output.mkdir(parents=True, exist_ok=False)
    results = []
    for suffix, file in [('API', 'test_api_contract.py'), ('PARITY', 'test_parity.py'), ('UI', 'test_ui_contract.py')]:
        command = [sys.executable, '-B', '-m', 'unittest', 'discover', '-s', 'script/test', '-p', file, '-v']
        prefix = 'BASE-STATIC-' + suffix
        start = datetime.datetime.now(datetime.timezone.utc).isoformat()
        error = None
        code = None
        stdout_path = args.output / (prefix + '.stdout.txt')
        stderr_path = args.output / (prefix + '.stderr.txt')
        with stdout_path.open('wb') as stdout, stderr_path.open('wb') as stderr:
            try:
                code = subprocess.run(command, cwd=root / args.source, stdout=stdout, stderr=stderr, timeout=180).returncode
            except (OSError, subprocess.TimeoutExpired) as exc:
                error = str(exc)
                stderr.write(error.encode())
        report = stdout_path.read_bytes() + b'\n' + stderr_path.read_bytes()
        status = classify(code, error, report)
        test_file = root / args.source / 'script/test' / file
        result = dict(id=prefix, source=args.source, commit=commit, command=command,
                      started_at=start, ended_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                      exit_code=code, status=status,
                      environment=platform.platform(), python=platform.python_version(),
                      layer='static-source-contract', error=error,
                      test_sha256=hashlib.sha256(test_file.read_bytes()).hexdigest() if test_file.is_file() else None,
                      stdout=prefix + '.stdout.txt', stderr=prefix + '.stderr.txt')
        results.append(result)
        print(prefix, result['status'])
    (args.output / 'results.json').write_text(json.dumps(results, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    return 0 if all(x['status'] == '通过' for x in results) else 1


if __name__ == '__main__':
    sys.exit(main())
