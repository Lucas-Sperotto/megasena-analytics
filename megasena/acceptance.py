"""Independent data-integrity and synthetic integration checks."""
import hashlib
import json
import sqlite3
from contextlib import closing
from pathlib import Path
from .data import load,normalize
from .evaluation import dataset_digest

def audit_db(path):
    uri=Path(path).resolve().as_uri()+"?mode=ro"
    with closing(sqlite3.connect(uri,uri=True,timeout=10)) as db:
        db.execute("PRAGMA query_only=ON")
        db.execute("BEGIN")
        integrity=[r[0] for r in db.execute("PRAGMA integrity_check")]
        if integrity!=["ok"]: raise ValueError("SQLite integrity_check falhou")
        rows=load(db)
        by_id={r[0]:r for r in rows}
        revisions=0
        for contest,sha,source,raw in db.execute("SELECT contest,sha256,source,raw FROM revisions"):
            if hashlib.sha256(raw.encode()).hexdigest()!=sha: raise ValueError(f"Hash de revisão inválido: {contest}")
            if normalize(json.loads(raw))!=by_id.get(contest): raise ValueError(f"Revisão inconsistente: {contest}")
            if not source: raise ValueError("Origem ausente")
            revisions+=1
        # Pre-v0.2 rows may legitimately lack recorded revisions.
        missing=db.execute("""SELECT count(*) FROM draws d WHERE NOT EXISTS
            (SELECT 1 FROM revisions r WHERE r.contest=d.contest AND r.sha256=d.sha256)""").fetchone()[0]
    return {"integrity":"ok","contests":len(rows),"latest_contest":rows[-1][0],"latest_date":rows[-1][1],
            "dataset_sha256":dataset_digest(rows),"revisions":revisions,"current_payloads_without_revision":missing,
            "note":"Internal integrity only; does not prove official-source completeness or authenticity."}
