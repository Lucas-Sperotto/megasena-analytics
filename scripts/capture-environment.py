"""Record an installed environment without downloading or changing packages."""
import argparse
import importlib.metadata
import json
import platform
import re
import subprocess
import sys
from pathlib import Path

def capture(directory):
    target = Path(directory)
    target.mkdir(mode=0o700)
    versions = {}
    for dist in importlib.metadata.distributions():
        name = re.sub(r"[-_.]+", "-", dist.metadata["Name"]).lower()
        if name in versions and versions[name] != dist.version:
            raise ValueError("Conflicting installed distributions: " + name)
        versions[name] = dist.version
    freeze = subprocess.check_output([sys.executable, "-m", "pip", "freeze", "--all"], text=True)
    (target / "pip-freeze.txt").write_text(freeze, encoding="utf-8")
    (target / "environment.json").write_text(json.dumps({
        "python": sys.version, "platform": platform.platform(),
        "machine": platform.machine(), "packages": dict(sorted(versions.items())),
        "note": "Installed versions only. Not a hash-locked wheel set or proof of wheel origin."
    }, indent=2) + "\n", encoding="utf-8")
    result = subprocess.run([sys.executable, "-m", "pip", "check"],
                            capture_output=True, text=True)
    (target / "pip-check.txt").write_text(result.stdout + result.stderr, encoding="utf-8")
    if result.returncode:
        raise RuntimeError("pip check failed; see pip-check.txt")
    return target

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory")
    print(capture(parser.parse_args().directory))
