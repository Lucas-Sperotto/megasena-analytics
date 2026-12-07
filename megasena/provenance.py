"""Stable provenance for Python CLI JSON output; protocol versions remain separate."""
from .pipeline import code_identity

def provenance():
    meta=code_identity()
    return {"software_version":meta["version"],"git_commit":meta["git"],"source_sha256":meta["source_sha256"],
            "python":meta["python"],"platform":meta["platform"],"packages":meta["packages"]}
