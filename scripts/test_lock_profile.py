"""Offline regression checks for wheel-lock tooling; no downloads."""
import importlib.util
import tempfile
import unittest
import zipfile
from pathlib import Path
from packaging.tags import Tag

spec = importlib.util.spec_from_file_location("lock_profile", Path(__file__).with_name("lock-profile.py"))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


class LockToolTests(unittest.TestCase):
    def test_snapshot(self):
        pins = mod.pinned(mod.SNAPSHOT.read_text())
        self.assertEqual(len(pins), 41)
        self.assertEqual(pins["torch"], "2.9.1+cu130")
        with self.assertRaises(ValueError):
            mod.pinned("numpy==1\nNumPy==2")

    def test_wheel_hash_and_metadata(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            wheel = root / "sample-1.0-py3-none-any.whl"
            with zipfile.ZipFile(wheel, "w") as z:
                z.writestr("sample-1.0.dist-info/METADATA", "Name: sample\nVersion: 1.0\n")
                z.writestr("sample/_vendor/other-9.0.dist-info/METADATA",
                           "Name: other\nVersion: 9.0\n")
            tags = {Tag("py3", "none", "any")}
            inventory = mod.wheel_inventory(root, tags)
            self.assertEqual(inventory["sample"]["sha256"], mod.digest(wheel))
            with self.assertRaises(ValueError):
                mod.wheel_inventory(root, {Tag("cp312", "cp312", "linux_x86_64")})
            out = root / "lock"
            out.mkdir()
            mod.write_lock(out, inventory)
            self.assertEqual((out / "requirements.lock").read_text(),
                             "sample==1.0 --hash=sha256:" + mod.digest(wheel) + "\n")
            with zipfile.ZipFile(wheel, "w") as z:
                z.writestr("sample-1.0.dist-info/METADATA", "Name: sample\nVersion: 2.0\n")
            for p in out.iterdir():
                p.unlink()
            out.rmdir()
            with self.assertRaises(ValueError):
                mod.wheel_inventory(root, tags)

    def test_duplicate_top_level_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            wheel = root / "sample-1.0-py3-none-any.whl"
            with zipfile.ZipFile(wheel, "w") as z:
                z.writestr("sample-1.0.dist-info/METADATA", "Name: sample\nVersion: 1.0\n")
                z.writestr("other-1.0.dist-info/METADATA", "Name: other\nVersion: 1.0\n")
            with self.assertRaises(ValueError):
                mod.wheel_inventory(root, {Tag("py3", "none", "any")})

    def test_reuse_and_profile_validation(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "source"
            dest = root / "dest"
            source.mkdir()
            dest.mkdir()
            wheel = source / "sample-1.0-py3-none-any.whl"
            wheel.write_bytes(b"test bytes")
            mod.copy_wheelhouse(source, dest)
            self.assertEqual(mod.digest(wheel), mod.digest(dest / wheel.name))
            self.assertEqual(wheel.read_bytes(), b"test bytes")
            (source / "unexpected.txt").write_text("not a wheel")
            with self.assertRaises(ValueError):
                mod.copy_wheelhouse(source, dest)
        versions = mod.pinned(mod.SNAPSHOT.read_text())
        common = {n: versions[n] for n in mod.SCIENCE + mod.TOOLCHAIN}
        mod.validate_versions("science", common, versions, common)
        with self.assertRaises(ValueError):
            mod.validate_versions("science", {}, versions, common)
        with self.assertRaises(ValueError):
            mod.validate_versions("cuda", common, versions, common)

    def test_cpu_only_xgboost_distribution(self):
        versions = mod.pinned(mod.SNAPSHOT.read_text())
        common = mod.cpu_constraints(versions)
        self.assertEqual(common["xgboost-cpu"], versions["xgboost"])
        self.assertNotIn("xgboost", common)
        full = {n: common[n] for n in mod.FULL + mod.TOOLCHAIN}
        full["torch"] = "2.9.1+cpu"
        mod.validate_versions("full-cpu", full, versions, common)
        wrong = dict(full, xgboost=versions["xgboost"])
        with self.assertRaises(ValueError):
            mod.validate_versions("full-cpu", wrong, versions, common)
        with self.assertRaises(ValueError):
            mod.validate_versions("full-cpu", dict(full, **{"nvidia-nccl-cu13": "2.27.7"}),
                                  versions, common)
        with self.assertRaises(ValueError):
            mod.validate_versions("full-cpu", {n: v for n, v in full.items()
                                                if n != "xgboost-cpu"}, versions, common)


if __name__ == "__main__":
    unittest.main()
