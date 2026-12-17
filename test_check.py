import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent


def cli(path, *options):
    return subprocess.run([sys.executable, str(HERE / "check.py"), str(path), *options], capture_output=True, text=True)


class CheckTest(unittest.TestCase):
    def test_sample(self):
        result = cli(HERE / "sample.csv")
        self.assertEqual(result.returncode, 1)
        for phrase in ("Unique readings: 3; notices: 4", "duplicate timestamp", "out of order", "85 C", "gap of 120s"):
            self.assertIn(phrase, result.stdout)

    def check_text(self, body):
        with tempfile.TemporaryDirectory() as folder:
            file = Path(folder) / "reading.csv"
            file.write_text("timestamp,temperature_c\n" + body, encoding="utf-8")
            return cli(file)

    def test_clean(self):
        result = self.check_text("2026-12-17T09:00:00Z,24\n2026-12-17T09:01:00Z,55\n")
        self.assertEqual(result.returncode, 0)
        self.assertIn("notices: 0", result.stdout)

    def test_no_timezone(self):
        result = self.check_text("2026-12-17T09:00:00,24\n")
        self.assertEqual(result.returncode, 2)
        self.assertIn("offset timestamp", result.stderr)

    def test_nonfinite(self):
        self.assertEqual(self.check_text("2026-12-17T09:00:00Z,NaN\n").returncode, 2)

    def test_bad_interval(self):
        self.assertEqual(cli(HERE / "sample.csv", "--interval", "0").returncode, 2)
