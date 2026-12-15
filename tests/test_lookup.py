"""Offline acceptance and failure checks using disposable input copies."""
import csv
import hashlib
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class LookupTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.work = Path(tmp.name)
        self.lookup = self.work / 'input' / 'lookup.csv'
        self.lookup.parent.mkdir()
        shutil.copyfile(ROOT / 'input' / 'lookup.csv', self.lookup)

    def execute(self, name):
        shutil.copyfile(ROOT / name, self.work / name)
        return subprocess.run(
            [sys.executable, '-I', name], cwd=self.work, text=True,
            capture_output=True, timeout=120, check=False
        )

    def test_isolated_replay(self):
        """No precomputed files or manuscript needed for the replay."""
        shutil.copyfile(ROOT / 'input' / 'folds.csv', self.lookup.parent / 'folds.csv')
        shutil.copyfile(ROOT / 'expected.sha256', self.work / 'expected.sha256')
        result = self.execute('reproduce.py')
        self.assertEqual(result.returncode, 0, result.stderr)
        output, = self.work.glob('run_*')
        files = {f.name for f in output.iterdir() if f.name != 'run.log'}
        self.assertEqual(files, {f.name for f in (ROOT / 'precomputed').iterdir()})
        for key in files:
            self.assertEqual((output / key).read_bytes(), (ROOT / 'precomputed' / key).read_bytes(), key)
        with (output / 'S5.csv').open(encoding='utf-8-sig', newline='') as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 16)
        for r in rows:
            self.assertEqual(int(r['switches']), sum(int(r[k]) for k in ('gain','loss','both','neither')))
        with (output / 'training.csv').open(encoding='utf-8-sig', newline='') as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 256)
        for r in rows:
            train, held = (set(map(int, r[k].split())) for k in ('train','excluded'))
            self.assertIn(int(r['world']), held)
            self.assertFalse(train & held)
            self.assertEqual(train | held, set(range(128)))
            self.assertEqual(len(held), 1 if r['split'] == 'loo' else 16)

    def test_digests(self):
        paths = {}
        for line in (ROOT / 'expected.sha256').read_text().splitlines():
            digest, name = line.split()
            path = (ROOT if name.startswith('input/') else ROOT / 'precomputed') / name
            self.assertNotIn(path, paths)
            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), digest, name)
            paths[path] = digest
        self.assertEqual(set(paths), set((ROOT/'input').iterdir()) | set((ROOT/'precomputed').iterdir()))

    def test_standalone_check(self):
        result = self.execute('independent_check.py')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(result.stdout.rstrip().endswith('PASS'))

    def test_changed_answer_is_detected(self):
        key = b'410M_t16000,66,0,1,P,18536,'
        data = self.lookup.read_bytes()
        self.assertEqual(data.count(key), 1)
        self.lookup.write_bytes(data.replace(key + b'9729,', key + b'18536,'))
        result = self.execute('independent_check.py')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('Matched and split', result.stderr)

    def test_duplicate_item_is_rejected(self):
        data = self.lookup.read_bytes()
        self.lookup.write_bytes(data + data.splitlines()[1] + b'\n')
        result = self.execute('independent_check.py')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('Key collision', result.stderr)


if __name__ == '__main__':
    unittest.main()
