"""Regression tests for the standalone manuscript checks."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[1]


class TableTests(unittest.TestCase):
    def test_rank_and_directory(self):
        for tool in ['rank_tables.py', 'directory_check.py']:
            with self.subTest(tool=tool):
                result = subprocess.run([sys.executable, '-I', str(ROOT / tool)],
                                        capture_output=True, text=True, check=True)
                self.assertIn('PASS', result.stdout)

    def test_directory_duplicate_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            script = Path(tmp) / 'directory_check.py'
            shutil.copyfile(ROOT / script.name, script)
            raw = (ROOT / 'directory.csv').read_bytes()
            (script.parent / 'directory.csv').write_bytes(raw + raw.splitlines()[1] + b'\n')
            result = subprocess.run([sys.executable, '-I', str(script)], capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(b'Invalid trial', result.stderr)

    def test_directory_preserved_totals(self):
        with tempfile.TemporaryDirectory() as tmp:
            script = Path(tmp) / "directory_check.py"
            shutil.copyfile(ROOT / script.name, script)
            lines = (ROOT / "directory.csv").read_bytes().splitlines(keepends=True)
            # Trials 0 and 8 belong to G00 and differ in self correctness.
            a, b = (lines[i].split(b",") for i in (1, 9))
            self.assertEqual(a[1:4], b[1:4])
            self.assertNotEqual(a[4], b[4])
            a[4], b[4] = b[4], a[4]
            lines[1], lines[9] = b",".join(a), b",".join(b)
            (script.parent / "directory.csv").write_bytes(b"".join(lines))
            result = subprocess.run([sys.executable, "-I", str(script)], capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(b"Directory input digest mismatch", result.stderr)

    def test_main_text_and_link_change(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            (base / "input").mkdir()
            for name in ["main_check.py", "input/lookup.csv", "directory.csv", "native_links.csv"]:
                shutil.copyfile(ROOT / name, base / name)
            cmd = [sys.executable, "-I", str(base / "main_check.py")]
            subprocess.run(cmd, check=True, capture_output=True)
            f = base / "native_links.csv"
            f.write_bytes(f.read_bytes().replace(b"316,01,", b"316,02,"))
            result = subprocess.run(cmd, capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(b"Link file digest", result.stderr)
