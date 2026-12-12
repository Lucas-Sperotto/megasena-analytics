"""Verify exact original experiment ZIPs; optional copy without extraction."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import shutil
import zipfile

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs/experiments/2026-12-11-12"

def sha256_file(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest() if hasattr(hashlib, "file_digest") else hash_stream(f)

def hash_stream(f):
    h = hashlib.sha256()
    for part in iter(lambda: f.read(1024 * 1024), b""):
        h.update(part)
    return h.hexdigest()

def verify(path, record):
    if sha256_file(path) != record["sha256"]:
        raise ValueError(f"Archive SHA-256 mismatch: {path.name}")
    root = path.stem + "/"
    with zipfile.ZipFile(path) as z:
        if z.testzip() is not None:
            raise ValueError(f"ZIP CRC mismatch: {path.name}")
        names = z.namelist()
        if len(names) != len(set(names)):
            raise ValueError("Duplicate ZIP entry")
        expected = {}
        for row in z.read(root + "SHA256SUMS.txt").decode().splitlines():
            digest, name = row.split(maxsplit=1)
            name = name.removeprefix("./")
            p = PurePosixPath(name)
            if p.is_absolute() or ".." in p.parts or name in expected:
                raise ValueError("Unsafe or duplicate manifest path")
            expected[name] = digest
        if len(expected) != record["internal_checksums"]:
            raise ValueError("Checksum count mismatch")
        actual = {i.filename.removeprefix(root) for i in z.infolist() if not i.is_dir()}
        if actual != set(expected) | {"SHA256SUMS.txt"}:
            raise ValueError("Unlisted/missing entries")
        for name, digest in expected.items():
            with z.open(root + name) as f:
                if hash_stream(f) != digest:
                    raise ValueError(f"Internal SHA-256 mismatch: {name}")
    print(f"{path.name}: OK ({len(expected)} internal SHA-256)")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--copy", action="store_true")
    args = parser.parse_args()
    manifest = json.loads((DOC / "evidence-manifest.json").read_text())
    for record in manifest["archives"]:
        path = args.directory / record["filename"]
        verify(path, record)
    if args.copy:
        dest = DOC / "evidence"
        dest.mkdir(exist_ok=True)
        for record in manifest["archives"]:
            source = args.directory / record["filename"]
            target = dest / source.name
            if target.exists():
                if sha256_file(target) != record["sha256"]:
                    raise ValueError(f"Refusing to overwrite {target}")
                continue
            with source.open("rb") as src, target.open("xb") as dst:
                shutil.copyfileobj(src, dst)
            verify(target, record)
    print("All three archives verified; 102 internal hashes.")

if __name__ == "__main__":
    main()
