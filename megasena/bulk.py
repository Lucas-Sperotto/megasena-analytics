"""Consolidated official workbook ingestion, provenance and exports."""
import csv
import hashlib
import math
import os
import re
import tempfile
import unicodedata
from datetime import date, datetime
from pathlib import Path
from urllib.request import Request, urlopen
from .data import normalize, store, load, strict_integer

BULK_URL = "https://servicebus2.caixa.gov.br/portaldeloterias/api/resultados/download?modalidade=Mega-Sena"
MAX_BYTES = 25 * 1024 * 1024

def download(directory):
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    with urlopen(Request(BULK_URL, headers={"User-Agent":"megasena-analytics/0.2"}),timeout=90) as response:
        content = response.read(MAX_BYTES+1)
    if len(content)>MAX_BYTES or not content.startswith(b"PK"):
        raise ValueError("Resposta não é XLSX válido ou excede limite")
    path = directory / (hashlib.sha256(content).hexdigest()+".xlsx")
    if not path.exists():
        with tempfile.NamedTemporaryFile(dir=directory,delete=False) as temp:
            temp.write(content)
        os.replace(temp.name,path)
    return path

def key(v):
    return re.sub(r"[^a-z0-9]","",unicodedata.normalize("NFKD",str(v)).encode("ascii","ignore").decode().lower())

def integer(v):
    if isinstance(v,bool) or v is None:
        raise ValueError("Valor inteiro ausente ou inválido")
    if isinstance(v,float) and (not math.isfinite(v) or not v.is_integer()):
        raise ValueError("Valor não inteiro")
    return int(v) if isinstance(v,float) else strict_integer(v)

def parse_rows(rows):
    positions = None
    result = {}
    for row in rows:
        if not any(v is not None and str(v).strip() for v in row):
            continue
        if positions is None:
            keys = {key(v):i for i,v in enumerate(row) if v is not None}
            aliases = [("concurso","numerodoconcurso","numeroconcurso"),
                       ("datadosorteio","datasorteio","dataapuracao","datadaapuracao"),
                       *[(f"bola{i}",f"dezena{i}") for i in range(1,7)]]
            matches = [[keys[k] for k in group if k in keys] for group in aliases]
            if any(not group for group in matches):
                continue
            if any(len(group)!=1 for group in matches):
                raise ValueError("Cabeçalho ambíguo")
            positions = [group[0] for group in matches]
            continue
        values = [row[i] if i<len(row) else None for i in positions]
        d = values[1]
        if isinstance(d,(datetime,date)):
            d = d.strftime("%d/%m/%Y")
        obj = {"numero":integer(values[0]),"dataApuracao":str(d),"listaDezenas":[integer(v) for v in values[2:]]}
        n,_,_ = normalize(obj)
        if n in result:
            raise ValueError(f"Concurso duplicado no arquivo: {n}")
        result[n] = obj
    if not result or any(n!=i for i,n in enumerate(sorted(result),1)):
        raise ValueError("Planilha sem histórico contínuo desde concurso 1 ou cabeçalhos incompatíveis")
    normalized = [normalize(result[i]) for i in sorted(result)]
    if any(a[1]>b[1] for a,b in zip(normalized,normalized[1:])):
        raise ValueError("Datas fora de ordem na planilha")
    return [result[i] for i in sorted(result)]

def import_workbook(db,path):
    import zipfile
    try:
        import defusedxml  # required XML protection
        from openpyxl import load_workbook
        from openpyxl.xml import DEFUSEDXML
        if not DEFUSEDXML: raise RuntimeError("Proteção XML desativada")
    except ImportError as exc:
        raise RuntimeError("Instale requirements-bulk.txt no ambiente virtual") from exc
    path = Path(path)
    if path.stat().st_size>MAX_BYTES:
        raise ValueError("Arquivo grande demais")
    with zipfile.ZipFile(path) as archive:
        if sum(i.file_size for i in archive.infolist())>100*1024*1024:
            raise ValueError("XLSX descompactado excede limite")
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    wb = load_workbook(path,read_only=True,data_only=True,keep_links=False)
    try:
        objs = parse_rows(wb.active.iter_rows(values_only=True))
    finally:
        wb.close()
    # Single transaction: a conflicting historical record rolls back all rows.
    with db:
        db.execute("BEGIN IMMEDIATE")
        for obj in objs:
            store(db,obj,source="xlsx:"+digest,transaction=False)
    return {"imported":len(objs),"last_contest":objs[-1]["numero"],"file_sha256":digest}

def export(db,path):
    rows = load(db)
    path = Path(path)
    path.parent.mkdir(parents=True,exist_ok=True)
    columns = ["contest","date",*[f"n{i}" for i in range(1,7)]]
    records = [(n,d,*nums) for n,d,nums in rows]
    suffix = path.suffix.lower()
    if suffix not in (".csv",".parquet"):
        raise ValueError("Use .csv ou .parquet")
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as handle:
        tmp = Path(handle.name)
    try:
        if suffix==".csv":
            with tmp.open("w",encoding="utf-8",newline="") as handle:
                writer=csv.writer(handle); writer.writerow(columns); writer.writerows(records)
        else:
            try:
                import pyarrow as pa
                import pyarrow.parquet as pq
            except ImportError as exc:
                raise RuntimeError("Parquet requer requirements-parquet.txt") from exc
            pq.write_table(pa.table({c:[r[i] for r in records] for i,c in enumerate(columns)}),tmp)
        os.replace(tmp,path)
    finally:
        tmp.unlink(missing_ok=True)
    return {"exported":len(rows),"path":str(path),"sha256":hashlib.sha256(path.read_bytes()).hexdigest()}
