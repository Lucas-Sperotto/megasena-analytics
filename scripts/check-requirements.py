"""Validate PEP 508 requirements in the repository, without resolving packages."""
from pathlib import Path
from packaging.requirements import Requirement

ROOT = Path(__file__).resolve().parent.parent

def main():
    for path in sorted(ROOT.glob("requirements*.txt")):
        for number, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            line = raw.partition("#")[0].strip()
            if not line:
                continue
            if line.startswith("-r "):
                name = line[3:].strip()
                if Path(name).name != name or not (ROOT / name).is_file():
                    raise ValueError(f"{path.name}:{number}: invalid include")
            elif line.startswith("--index-url "):
                if line != "--index-url https://download.pytorch.org/whl/cpu":
                    raise ValueError(f"{path.name}:{number}: unreviewed index")
            else:
                try:
                    Requirement(line)
                except ValueError as exc:
                    raise ValueError(f"{path.name}:{number}: {exc}") from exc
        print(path.name + ": OK")

if __name__ == "__main__":
    main()
