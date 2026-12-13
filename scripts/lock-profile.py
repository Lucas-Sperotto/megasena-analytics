"""Build and test platform-specific wheel locks without modifying the source venv.

Run explicitly on the validated Linux x86_64 CPython 3.12 MyHoneyBee environment.
Downloads and installations occur only in a new output directory.
A downloaded wheel hash is not proof that the historical installation used it.
"""
import argparse
import email
import hashlib
import json
import os
import platform
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

from packaging.tags import sys_tags
from packaging.utils import canonicalize_name, parse_wheel_filename
from packaging.version import Version

ROOT = Path(__file__).resolve().parent.parent
SNAPSHOT = ROOT / "locks" / "observed-cuda-py312-linux-x86_64.txt"
PYPI = "https://pypi.org/simple"
TORCH = {"cuda": "https://download.pytorch.org/whl/cu130",
         "full-cpu": "https://download.pytorch.org/whl/cpu"}
TOOLCHAIN = ("pip", "setuptools", "wheel", "packaging")
SCIENCE = ("openpyxl", "defusedxml", "scipy", "scikit-learn")
FULL = SCIENCE + ("xgboost-cpu", "pyarrow")


def pinned(text):
    result = {}
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        name, separator, version = line.partition("==")
        if not separator or not name or not version:
            raise ValueError("Expected exact pins")
        name = canonicalize_name(name)
        if name in result:
            raise ValueError("Duplicate pin: " + name)
        result[name] = str(Version(version))
    return result


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def wheel_inventory(directory, compatible=None):
    tags = set(sys_tags()) if compatible is None else set(compatible)
    inventory = {}
    for path in sorted(directory.iterdir()):
        if not path.is_file() or path.is_symlink() or path.suffix != ".whl":
            raise ValueError("Unexpected wheelhouse entry: " + path.name)
        name, version, _, wheel_tags = parse_wheel_filename(path.name)
        name = canonicalize_name(name)
        if name in inventory or not (tags & wheel_tags):
            raise ValueError("Duplicate or incompatible wheel: " + path.name)
        with zipfile.ZipFile(path) as z:
            # Only the distribution's top-level metadata, not vendored
            # packages nested within e.g. setuptools/_vendor/.
            names = [n for n in z.namelist()
                     if n.count("/") == 1 and n.endswith(".dist-info/METADATA")]
            if len(names) != 1 or z.getinfo(names[0]).file_size > 1024 * 1024:
                raise ValueError("Invalid wheel metadata: " + path.name)
            metadata = email.message_from_bytes(z.read(names[0]))
            if (canonicalize_name(metadata["Name"]) != name
                    or Version(metadata["Version"]) != version):
                raise ValueError("Wheel metadata mismatch: " + path.name)
        inventory[name] = {"version": str(version), "filename": path.name,
                           "bytes": path.stat().st_size, "sha256": digest(path)}
    if not inventory:
        raise ValueError("Empty wheelhouse")
    return inventory


def write_lock(out, inventory):
    lines = [f"{name}=={row['version']} --hash=sha256:{row['sha256']}"
             for name, row in sorted(inventory.items())]
    (out / "requirements.lock").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (out / "wheels.json").write_text(json.dumps(inventory, indent=2, sort_keys=True)
                                    + "\n", encoding="utf-8")


def execute(args, log, env):
    print("Stage: " + log.name, flush=True)
    with log.open("x", encoding="utf-8") as f:
        f.write("Command: " + repr([str(a) for a in args]) + "\n")
        f.flush()
        subprocess.run([str(a) for a in args], cwd=ROOT, env=env,
                       stdout=f, stderr=subprocess.STDOUT, check=True)


def copy_wheelhouse(source, destination):
    """Reuse previously downloaded wheels without editing the originals."""
    source = source.resolve(strict=True)
    if not source.is_dir():
        raise ValueError("Reuse source must be a directory")
    entries = sorted(source.iterdir())
    if not entries:
        raise ValueError("Empty reuse source")
    for path in entries:
        if not path.is_file() or path.is_symlink() or path.suffix != ".whl":
            raise ValueError("Unexpected reuse entry: " + path.name)
        target = destination / path.name
        shutil.copyfile(path, target)
        if digest(path) != digest(target):
            raise ValueError("Copy hash mismatch: " + path.name)


def cpu_constraints(versions):
    common = {n: v for n, v in versions.items()
              if n not in ("torch", "triton", "xgboost") and not n.startswith("nvidia-")}
    # Same upstream release, distinct CPU-only distribution on PyPI.
    common["xgboost-cpu"] = versions["xgboost"]
    return common


def validate_versions(profile, actual, versions, common):
    if profile == "cuda":
        if actual != versions:
            raise ValueError("CUDA wheel set differs from observed version pins")
        return
    roots = SCIENCE if profile == "science" else FULL
    for name in roots + TOOLCHAIN:
        if actual.get(name) != common[name]:
            raise ValueError("Missing or incorrect required wheel: " + name)
    for name, version in actual.items():
        if name in common and version != common[name]:
            raise ValueError("Wheel violates observed constraint: " + name)
    if any(n.startswith("nvidia-") or n == "triton" for n in actual):
        raise ValueError("Unexpected CUDA dependency in CPU profile")
    if profile == "full-cpu" and actual.get("torch") != "2.9.1+cpu":
        raise ValueError("Expected explicit CPU wheel")
    if "xgboost" in actual:
        raise ValueError("Use xgboost-cpu, not the GPU-enabled xgboost distribution")
    if profile == "science" and any(n in actual for n in ("torch", "xgboost-cpu", "pyarrow")):
        raise ValueError("Unexpected full-profile dependency in science profile")


def build(profile, out, reuse=None):
    if (sys.implementation.name != "cpython" or sys.version_info[:2] != (3, 12)
            or sys.platform != "linux" or platform.machine() != "x86_64"):
        raise ValueError("This recipe requires Linux x86_64 CPython 3.12")
    out = out.resolve()
    out.mkdir(mode=0o700, parents=False, exist_ok=False)
    status = out / "status.txt"
    status.write_text("running\n")
    try:
        versions = pinned(SNAPSHOT.read_text(encoding="utf-8"))
        wheels = out / "wheels"
        wheels.mkdir()
        env = {k: v for k, v in os.environ.items() if not k.startswith("PIP_")}
        env.pop("PYTHONPATH", None)
        env.pop("PYTHONHOME", None)
        env.pop("MEGASENA_TEST_CUDA", None)
        env.update(PIP_CONFIG_FILE=os.devnull, PIP_DISABLE_PIP_VERSION_CHECK="1",
                   OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
        common = cpu_constraints(versions)
        constraints = out / "constraints.txt"
        constraints.write_text("".join(f"{n}=={v}\n" for n, v in sorted(common.items())))
        downloader = [sys.executable, "-m", "pip", "download", "--only-binary=:all:",
                      "--no-cache-dir", "--dest", str(wheels)]
        if reuse is not None:
            print("Stage: reuse existing wheelhouse", flush=True)
            copy_wheelhouse(reuse, wheels)
        else:
            torch_wheel = None
            if profile in TORCH:
                version = versions["torch"] if profile == "cuda" else "2.9.1+cpu"
                execute(downloader + ["--no-deps", "--index-url", TORCH[profile],
                                      "torch==" + version], out / "download-torch.log", env)
                found = list(wheels.glob("torch-*.whl"))
                if len(found) != 1:
                    raise ValueError("Expected exactly one torch wheel")
                torch_wheel = found[0]
            if profile == "cuda":
                requested = out / "requested.txt"
                requested.write_text("".join(f"{n}=={v}\n" for n, v in sorted(versions.items())
                                             if n != "torch"))
                execute(downloader + ["--no-deps", "--index-url", PYPI, "-r", str(requested)],
                        out / "download-pypi.log", env)
            else:
                roots = SCIENCE if profile == "science" else FULL
                requirements = [f"{n}=={common[n]}" for n in roots + TOOLCHAIN]
                if torch_wheel:
                    requirements.append(str(torch_wheel))
                execute(downloader + ["--index-url", PYPI, "-c", str(constraints)] + requirements,
                        out / "download-pypi.log", env)
        inventory = wheel_inventory(wheels)
        actual = {n: row["version"] for n, row in inventory.items()}
        validate_versions(profile, actual, versions, common)
        for n, row in inventory.items():
            row["requested_index"] = (TORCH[profile] if n == "torch" else PYPI) if reuse is None else None
            row["retrieval"] = "download" if reuse is None else "local-wheelhouse-reuse"
        write_lock(out, inventory)
        (out / "recipe.json").write_text(json.dumps({
            "profile": profile, "python": sys.version, "platform": platform.platform(),
            "snapshot_sha256": digest(SNAPSHOT),
            "retrieval": "download" if reuse is None else "local-wheelhouse-reuse",
            "code_commit": subprocess.check_output(
                ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
            "note": "Hashes of retrieved wheels, not historical wheel provenance."
        }, indent=2) + "\n")
        # An entirely new environment, never the validated source environment.
        venv = out / "venv"
        execute([sys.executable, "-m", "venv", str(venv)], out / "venv.log", env)
        python = venv / "bin" / "python"
        execute([python, "-m", "pip", "install", "--no-index", "--only-binary=:all:",
                 "--find-links", wheels, "--require-hashes", "--force-reinstall",
                 "-r", out / "requirements.lock"], out / "install.log", env)
        execute([python, "-m", "pip", "check"], out / "pip-check.txt", env)
        installed = subprocess.check_output([str(python), "-c",
            "import importlib.metadata as m,json,re; print(json.dumps({re.sub(r'[-_.]+','-',d.metadata['Name']).lower():d.version for d in m.distributions()}))"],
            env=env, text=True)
        if json.loads(installed) != actual:
            raise ValueError("Installed version set differs from locked wheel set")
        (out / "installed.json").write_text(installed)
        modules = ["numpy", "scipy", "sklearn", "openpyxl", "defusedxml"]
        if profile != "science":
            modules += ["xgboost", "pyarrow", "torch"]
        for module in modules:
            execute([python, "-c", f"import {module}"], out / f"import-{module}.log", env)
        if profile == "cuda":
            env.update(MEGASENA_TEST_CUDA="1", CUBLAS_WORKSPACE_CONFIG=":4096:8")
            execute([python, "-c", "import torch; assert torch.cuda.is_available()"],
                    out / "cuda-check.log", env)
        elif profile == "full-cpu":
            execute([python, "-c",
                     "import torch, xgboost; assert torch.version.cuda is None; "
                     "info=xgboost.build_info(); print(info); assert info.get('USE_CUDA') is False"],
                    out / "cpu-check.log", env)
        execute([python, "-m", "unittest", "discover", "-s", "tests", "-v"],
                out / "tests.log", env)
        status.write_text("complete\n")
        print("Locked and tested: " + str(out), flush=True)
    except BaseException:
        status.write_text("failed\n")
        raise


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", required=True, choices=("science", "full-cpu", "cuda"))
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--reuse-wheelhouse", type=Path,
                        help="Copy wheels from a previous download; no network resolution")
    args = parser.parse_args()
    build(args.profile, args.out, args.reuse_wheelhouse)
