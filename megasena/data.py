"""Official-source ingestion and integrity checks."""
import hashlib
import json
import sqlite3
import time
import sys
import math
import re
from datetime import datetime, timezone
from pathlib import Path
from contextlib import closing, contextmanager
from urllib.request import Request, urlopen

API = "https://servicebus2.caixa.gov.br/portaldeloterias/api/megasena"

@contextmanager
def writer_lock(path):
    """Serialize CLI collectors for the same canonical database on Linux.

    The persistent sidecar must not be removed while collectors may be active.
    SQLite transactions still protect the database from non-cooperating writers.
    """
    import fcntl
    import os
    target=Path(path).resolve()
    target.parent.mkdir(parents=True,exist_ok=True)
    lock=target.with_name(target.name+".collect.lock")
    fd=os.open(lock,os.O_RDWR|os.O_CREAT|os.O_NOFOLLOW|os.O_NONBLOCK,0o600)
    try:
        import stat
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise ValueError("Arquivo de lock inválido")
        try:
            fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise RuntimeError("Outra coleta está ativa para esta base") from exc
        yield
    finally:
        os.close(fd)

def connect(path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path, timeout=30)
    db.execute("PRAGMA journal_mode=WAL")
    db.execute("""CREATE TABLE IF NOT EXISTS draws (
        contest INTEGER PRIMARY KEY, date TEXT NOT NULL,
        numbers TEXT NOT NULL, raw TEXT NOT NULL, sha256 TEXT NOT NULL,
        fetched_at TEXT NOT NULL)""")
    db.execute("""CREATE TABLE IF NOT EXISTS revisions (
        contest INTEGER NOT NULL, sha256 TEXT NOT NULL, source TEXT NOT NULL,
        raw TEXT NOT NULL, fetched_at TEXT NOT NULL,
        PRIMARY KEY(contest,sha256,source))""")
    db.commit()
    return db

def read_only(path):
    """Open existing SQLite data without creating files or running migrations."""
    db=sqlite3.connect(Path(path).resolve().as_uri()+"?mode=ro",uri=True,timeout=10)
    db.execute("PRAGMA query_only=ON")
    return db

def strict_integer(value):
    if type(value) is int:
        return value
    if isinstance(value,str) and re.fullmatch(r"[0-9]{1,9}",value):
        return int(value)
    raise ValueError("Valor inteiro inválido")

def normalize(obj):
    if not isinstance(obj,dict) or not isinstance(obj.get("listaDezenas"),list):
        raise ValueError("Payload inválido")
    contest = strict_integer(obj["numero"])
    date = datetime.strptime(obj["dataApuracao"], "%d/%m/%Y").date().isoformat()
    nums = tuple(sorted(map(strict_integer, obj["listaDezenas"])))
    if not 1 <= contest <= 1_000_000 or len(nums) != 6 or len(set(nums)) != 6 or not all(1 <= n <= 60 for n in nums):
        raise ValueError("Concurso ou dezenas inválidos")
    return contest, date, nums

def store(db, obj, expected=None, source='api', transaction=True):
    contest, date, nums = normalize(obj)
    if expected is not None and contest != expected:
        raise ValueError("API retornou concurso diferente")
    raw = json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)
    digest = hashlib.sha256(raw.encode()).hexdigest()
    from contextlib import nullcontext
    with db if transaction else nullcontext():
        if transaction:
            db.execute("BEGIN IMMEDIATE")
        old = db.execute("SELECT date,numbers,raw,sha256,fetched_at FROM draws WHERE contest=?", (contest,)).fetchone()
        numbers = json.dumps(nums)
        if old and old[:2] != (date, numbers):
            raise ValueError(f"Conflito no concurso {contest}: revisão manual necessária")
        now = datetime.now(timezone.utc).isoformat()
        if old:
            known = db.execute("SELECT 1 FROM revisions WHERE contest=? AND sha256=?", (contest,old[3])).fetchone()
            if not known:
                db.execute("INSERT OR IGNORE INTO revisions VALUES (?,?,?,?,?)", (contest,old[3],"legacy",old[2],old[4]))
        db.execute("INSERT OR IGNORE INTO revisions VALUES (?,?,?,?,?)", (contest,digest,source,raw,now))
        # Never replace richer API payloads with projected spreadsheet rows.
        if not old or source == "api":
            db.execute("INSERT OR REPLACE INTO draws VALUES (?,?,?,?,?,?)",
                       (contest, date, numbers, raw, digest, now))
    return contest

def fetch(contest=None, attempts=3):
    url = API if contest is None else f"{API}/{contest}"
    for i in range(attempts):
        try:
            req = Request(url, headers={"Accept": "application/json", "User-Agent": "megasena-analytics/0.1 scientific research"})
            with urlopen(req, timeout=30) as response:
                raw=response.read(2_000_001)
                if len(raw)>2_000_000: raise ValueError("Payload excede limite")
                obj=json.loads(raw)
                normalize(obj)
                return obj
        except (OSError, ValueError, KeyError, TypeError) as exc:
            if i == attempts - 1:
                raise RuntimeError(f"Falha na API: {url}: {exc}") from exc
            time.sleep(2 ** (i+1))

def sync(db, delay=0.5, limit=None):
    if not math.isfinite(delay) or delay < 0.25:
        raise ValueError("Intervalo mínimo de 0,25 s")
    latest = fetch()
    end = normalize(latest)[0]
    local_max = db.execute("SELECT max(contest) FROM draws").fetchone()[0]
    if local_max is not None and end < local_max:
        raise ValueError("API retornou último concurso anterior à base local")
    store(db, latest)
    present = {r[0] for r in db.execute("SELECT contest FROM draws")}
    missing = [i for i in range(1, end+1) if i not in present]
    for i in missing[:limit]:
        time.sleep(delay)
        store(db, fetch(i), i)
        if i % 100 == 0:
            print(f"Importado até {i}", flush=True, file=sys.stderr)
    return {"latest": end, "remaining": sum(1 for i in range(1,end+1) if not db.execute("SELECT 1 FROM draws WHERE contest=?", (i,)).fetchone())}

def load(db, complete=True):
    result = []
    for contest, date, numbers, raw, digest in db.execute("SELECT contest,date,numbers,raw,sha256 FROM draws ORDER BY contest"):
        if hashlib.sha256(raw.encode()).hexdigest() != digest:
            raise ValueError(f"Hash inválido: {contest}")
        if normalize(json.loads(raw)) != (contest, date, tuple(json.loads(numbers))):
            raise ValueError(f"Dados derivados inconsistentes: {contest}")
        result.append((contest, date, tuple(json.loads(numbers))))
    if not result:
        raise ValueError("Base vazia; execute sync")
    if complete and any(r[0]!=i for i,r in enumerate(result,1)):
        raise ValueError("Histórico incompleto; execute sync novamente")
    if any(a[1] > b[1] for a,b in zip(result,result[1:])):
        raise ValueError("Datas fora de ordem")
    return result
