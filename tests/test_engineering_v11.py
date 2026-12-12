import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from megasena.data import connect, store, writer_lock
from megasena.ops import backup, verify_backup

ROOT = Path(__file__).resolve().parent.parent


class EngineeringTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.db = self.root / "draws.sqlite"
        with connect(self.db) as db:
            for n in (1, 2):
                store(db, {"numero": n, "dataApuracao": f"0{n}/01/2020",
                           "listaDezenas": list(range(n, n + 6))})
        db.close()

    def test_cli_writer_lock(self):
        with writer_lock(self.db):
            with self.assertRaises(RuntimeError):
                with writer_lock(self.db):
                    self.fail("Second writer got lock")
            for cmd in ("sync", "bulk"):
                p = subprocess.run([sys.executable, "-m", "megasena", "--db",
                                    str(self.db), cmd], cwd=ROOT, capture_output=True,
                                   text=True, timeout=10)
                self.assertEqual(p.returncode, 1)
                self.assertIn("Outra coleta", p.stderr)
        with writer_lock(self.db):
            pass

    def test_failed_backup_not_restorable(self):
        dest = self.root / "failed"
        with patch("megasena.ops.write_json", side_effect=OSError("injected failure")):
            with self.assertRaises(OSError):
                backup(self.db, dest)
        self.assertFalse((dest / "manifest.json").exists())
        with self.assertRaises(ValueError):
            verify_backup(dest)
        with self.assertRaises(FileExistsError):
            backup(self.db, dest)

    def test_report_publication(self):
        env = dict(os.environ, PYTHON=sys.executable)
        out = self.root / "good"
        args = ["bash", "scripts/run-report.sh", str(out), str(self.db), "audit-db"]
        p = subprocess.run(args, cwd=ROOT, env=env, capture_output=True, text=True, timeout=30)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertEqual((out / "status.txt").read_text().strip(), "complete")
        self.assertEqual(json.loads((out / "result.json").read_text())["contests"], 2)
        original = (out / "result.json").read_bytes()
        p = subprocess.run(args, cwd=ROOT, env=env, capture_output=True, timeout=30)
        self.assertNotEqual(p.returncode, 0)
        self.assertEqual((out / "result.json").read_bytes(), original)
        bad = self.root / "bad"
        p = subprocess.run(["bash", "scripts/run-report.sh", str(bad), str(self.db),
                            "infer", "--reps", "-1"], cwd=ROOT, env=env,
                           capture_output=True, text=True, timeout=30)
        self.assertNotEqual(p.returncode, 0)
        self.assertFalse((bad / "result.json").exists())
        self.assertTrue((bad / "status.txt").read_text().startswith("failed"))
