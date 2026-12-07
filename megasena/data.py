"""Official-source ingestion and integrity checks."""
import hashlib
import json
import sqlite3
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen

API = "https://servicebus2.caixa.gov.br/portaldeloterias/api/megasena"

def connect(path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path, timeout=30)
    db.execute("PRAGMA journal_mode=WAL")
    db.execute("""CREATE TABLE IF NOT EXISTS draws (
        contest INTEGER PRIMARY KEY, date TEXT NOT NULL,
        numbers TEXT NOT NULL, raw TEXT NOT NULL, sha256 TEXT NOT NULL,
        fetched_at TEXT NOT NULL)""")
    return db

def normalize(obj):
    contest = int(obj["numero"])
    date = datetime.strptime(obj["dataApuracao"], "%d/%m/%Y").date().isoformat()
    nums = tuple(sorted(map(int, obj["listaDezenas"])))
    if contest < 1 or len(nums) != 6 or len(set(nums)) != 6 or not all(1 <= n <= 60 for n in nums):
        raise ValueError("Concurso ou dezenas inválidos")
    return contest, date, nums

def store(db, obj, expected=None):
    contest, date, nums = normalize(obj)
    if expected is not None and contest != expected:
        raise ValueError("API retornou concurso diferente")
    raw = json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    digest = hashlib.sha256(raw.encode()).hexdigest()
    with db:
        old = db.execute("SELECT date,numbers FROM draws WHERE contest=?", (contest,)).fetchone()
        numbers = json.dumps(nums)
        if old and old != (date, numbers):
            raise ValueError(f"Conflito no concurso {contest}: revisão manual necessária")
        db.execute("INSERT OR REPLACE INTO draws VALUES (?,?,?,?,?,?)",
                   (contest, date, numbers, raw, digest, datetime.now(timezone.utc).isoformat()))
    return contest

def fetch(contest=None, attempts=3):
    url = API if contest is None else f"{API}/{contest}"
    for i in range(attempts):
        try:
            req = Request(url, headers={"Accept": "application/json", "User-Agent": "megasena-analytics/0.1 scientific research"})
            with urlopen(req, timeout=30) as response:
                return json.loads(response.read(2_000_000))
        except (OSError, ValueError) as exc:
            if i == attempts - 1:
                raise RuntimeError(f"Falha na API: {url}: {exc}") from exc
            time.sleep(2 ** (i+1))

def sync(db, delay=0.5, limit=None):
    if delay < 0.25:
        raise ValueError("Intervalo mínimo de 0,25 s")
    latest = fetch()
    end = store(db, latest)
    present = {r[0] for r in db.execute("SELECT contest FROM draws")}
    missing = [i for i in range(1, end+1) if i not in present]
    for i in missing[:limit]:
        time.sleep(delay)
        store(db, fetch(i), i)
        if i % 100 == 0:
            print(f"Importado até {i}", flush=True)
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
    if complete and [r[0] for r in result] != list(range(1,result[-1][0]+1)):
        raise ValueError("Histórico incompleto; execute sync novamente")
    if any(a[1] > b[1] for a,b in zip(result,result[1:])):
        raise ValueError("Datas fora de ordem")
    return result
