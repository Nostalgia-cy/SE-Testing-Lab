import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import subprocess
import sys
import json
import run_offline


class OfflineTests(unittest.TestCase):
    def test_real_discovery(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            suite = root / 'app/script/test'
            suite.mkdir(parents=True)
            header = 'import unittest\nclass T(unittest.TestCase):\n'
            for name, body in [
                ('api_contract', '    @unittest.skip("fixture")\n    def test_skip(self): pass'),
                ('parity', '    pass'),
                ('ui_contract', '    def test_ok(self): pass'),
            ]:
                (suite / ('test_' + name + '.py')).write_text(header + body)
            out = root / 'out'
            with patch.object(run_offline, '__file__', str(root / 'tests/baseline/run_offline.py')), \
                    patch.object(subprocess, 'check_output', return_value='fixture'), \
                    patch.object(sys, 'argv', ['runner', '--source', 'app', '--output', str(out)]):
                code = run_offline.main()
            rows = json.loads((out / 'results.json').read_text(encoding='utf-8'))
            self.assertEqual([row['status'] for row in rows], ['未执行', '未执行', '通过'])
            self.assertEqual(code, 1)

    def test_failure_precedes_skip(self):
        self.assertEqual(run_offline.classify(1, None, b'FAILED (skipped=1)'), '失败')

    def test_incomplete_summary(self):
        self.assertEqual(run_offline.classify(0, None, b'OK'), '阻塞')
        self.assertEqual(run_offline.classify(None, 'timeout', b''), '阻塞')
