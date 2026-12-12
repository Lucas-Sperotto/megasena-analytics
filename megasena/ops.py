"""Operational tools for the private scientific laboratory. Linux, no root."""
import argparse
import hashlib
import json
import os
import platform
import shutil
import socket
import sqlite3
import sys
import tempfile
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import build_opener, ProxyHandler
from .acceptance import audit_db
from .pipeline import digest, write_json, code_identity
from . import __version__

ROOT=Path(__file__).resolve().parent.parent

def preflight(db,port=8766):
    if not 1<=port<=65535: raise ValueError("Porta inválida")
    try:
        with socket.socket() as s:
            s.bind(("127.0.0.1",port))
        free=True
    except OSError: free=False
    space=shutil.disk_usage(ROOT)
    tools={name:bool(shutil.which(name)) for name in
           ("git","gcc","g++","make","mpicc","mpirun","nvcc","nvidia-smi","sbatch","srun","systemctl","flock")}
    return {"version":__version__,"python":platform.python_version(),"linux":sys.platform.startswith("linux"),
            "python_supported":sys.version_info>=(3,10),"logical_cpus":os.cpu_count(),
            "project_free_bytes":space.free,"database_exists":Path(db).is_file(),
            "loopback_port":port,"port_available":free,"tools":tools,
            "note":"Tool presence does not establish GPU, scheduler or MPI multi-node availability."}

def health(db,port=8766):
    if not 1<=port<=65535: raise ValueError("Porta inválida")
    result={"version":__version__,"database":"unavailable","dashboard":"unavailable"}
    try: result.update(database="ok",audit=audit_db(db))
    except (OSError,sqlite3.Error,ValueError,KeyError,TypeError) as e:
        result["database_error"]=str(e)
    try:
        opener=build_opener(ProxyHandler({}))
        with opener.open(f"http://127.0.0.1:{port}/healthz",timeout=3) as r:
            if r.status==200 and r.read(32)==b"ok": result["dashboard"]="ok"
    except OSError: pass
    result["healthy"]=result["database"]=="ok" and result["dashboard"]=="ok"
    return result

def backup(db,directory):
    """SQLite online backup; publish a new, immutable-by-convention bundle."""
    source=Path(db).resolve(); dest=Path(directory).absolute()
    if not source.is_file(): raise FileNotFoundError(source)
    if dest.exists() or dest.is_symlink(): raise FileExistsError(dest)
    dest.parent.mkdir(parents=True,exist_ok=True)
    # Reserve destination without replacing anything; manifest is published last.
    dest.mkdir(mode=0o700)
    try:
        with tempfile.TemporaryDirectory(dir=dest) as folder:
            temp=Path(folder)/"draws.sqlite"
            with closing(sqlite3.connect(source.as_uri()+"?mode=ro",uri=True,timeout=10)) as src, closing(sqlite3.connect(temp)) as target:
                src.backup(target)
                target.execute("PRAGMA journal_mode=DELETE")
            audit=audit_db(temp)
            manifest={"format":1,"created_utc":datetime.now(timezone.utc).isoformat(),
                      "version":__version__,"file":"draws.sqlite","sha256":digest(temp),
                      "audit":audit,"code":code_identity()}
            os.chmod(temp,0o600)
            os.link(temp,dest/"draws.sqlite")
            write_json(dest/"manifest.json",manifest)
        return manifest
    except BaseException:
        # Only this newly reserved destination is touched. Keep an incomplete
        # database for forensic inspection, but never leave a valid manifest
        # after a failed backup. A retry must use a new destination.
        (dest/"manifest.json").unlink(missing_ok=True)
        raise

def verify_backup(directory):
    root=Path(directory)
    manifest_path=root/"manifest.json"; db=root/"draws.sqlite"
    if manifest_path.is_symlink() or db.is_symlink() or not manifest_path.is_file() or not db.is_file():
        raise ValueError("Backup incompleto ou inválido")
    if manifest_path.stat().st_size>1024*1024: raise ValueError("Manifesto excede limite")
    with manifest_path.open(encoding="utf-8") as f: m=json.load(f)
    if m.get("format")!=1 or m.get("file")!="draws.sqlite" or digest(db)!=m.get("sha256"):
        raise ValueError("Hash ou formato do backup inválido")
    actual=audit_db(db)
    if actual!=m.get("audit"): raise ValueError("Auditoria do backup diverge")
    return m

def restore(directory,destination):
    """Restore to a NEW file, never overwrite a live database."""
    m=verify_backup(directory)
    dest=Path(destination).absolute()
    if any(p.exists() or p.is_symlink() for p in (dest,Path(str(dest)+"-wal"),Path(str(dest)+"-shm"),Path(str(dest)+"-journal"))):
        raise FileExistsError("Destino ou arquivos auxiliares já existem")
    dest.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as folder:
        tmp=Path(folder)/"restored.sqlite"
        shutil.copyfile(Path(directory)/"draws.sqlite",tmp)
        os.chmod(tmp,0o600)
        if digest(tmp)!=m["sha256"] or audit_db(tmp)!=m["audit"]:
            raise ValueError("Cópia restaurada diverge")
        os.link(tmp,dest)
    return {"restored":str(dest),"sha256":m["sha256"],"audit":m["audit"],
            "note":"Novo arquivo; nenhuma base ativa substituída."}

def quote_unit_path(path):
    # Avoid systemd percent expansion, whitespace and special quoting ambiguities.
    p=str(Path(path).absolute())
    if not p.startswith("/") or any(c not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789/_.-" for c in p):
        raise ValueError("Use caminho absoluto sem espaços ou caracteres especiais")
    return p

def prepare_services(directory,port=8766):
    if not 1<=port<=65535: raise ValueError("Porta inválida")
    root=quote_unit_path(ROOT)
    python=quote_unit_path(sys.executable)
    out=Path(directory).absolute()
    if out.exists() or out.is_symlink(): raise FileExistsError(out)
    out.mkdir(parents=True,mode=0o700)
    files={
      "megasena-dashboard.service":f"""[Unit]
Description=Mega-Sena private scientific dashboard
[Service]
WorkingDirectory={root}
ExecStart={python} -m megasena serve --port {port} --reports reports
Restart=on-failure
RestartSec=10
Nice=5
MemoryMax=512M
UMask=0077
NoNewPrivileges=true
[Install]
WantedBy=default.target
""",
      "megasena-daily.service":f"""[Unit]
Description=Mega-Sena daily scientific collection and analysis
[Service]
Type=oneshot
WorkingDirectory={root}
Environment=PYTHON={python}
ExecStart=/bin/bash {root}/scripts/daily.sh
Nice=10
CPUQuota=100%
MemoryMax=1G
TimeoutStartSec=3h
UMask=0077
NoNewPrivileges=true
""",
      "megasena-daily.timer":"""[Unit]
Description=Daily scientific data refresh
[Timer]
OnCalendar=*-*-* 04:00:00
Persistent=true
RandomizedDelaySec=15m
[Install]
WantedBy=timers.target
"""}
    for name,content in files.items():
        with (out/name).open("x",encoding="utf-8") as f: f.write(content)
    return {"directory":str(out),"files":sorted(files),"activated":False,
            "note":"Review and explicitly install as user units only after acceptance."}

def main():
    p=argparse.ArgumentParser(description="Local laboratory operations")
    p.add_argument("--db",default=os.environ.get("MEGASENA_DB","data/draws.sqlite"))
    sub=p.add_subparsers(dest="cmd",required=True)
    for name in ("preflight","health"):
        s=sub.add_parser(name); s.add_argument("--port",type=int,default=8766)
    for name in ("backup","verify-backup"):
        s=sub.add_parser(name); s.add_argument("directory")
    r=sub.add_parser("restore"); r.add_argument("directory"); r.add_argument("destination")
    u=sub.add_parser("prepare-services"); u.add_argument("directory"); u.add_argument("--port",type=int,default=8766)
    a=p.parse_args()
    if a.cmd=="preflight": result=preflight(a.db,a.port)
    elif a.cmd=="health": result=health(a.db,a.port)
    elif a.cmd=="backup": result=backup(a.db,a.directory)
    elif a.cmd=="verify-backup": result=verify_backup(a.directory)
    elif a.cmd=="restore": result=restore(a.directory,a.destination)
    else: result=prepare_services(a.directory,a.port)
    from .provenance import provenance
    print(json.dumps({**result,"provenance":provenance()},ensure_ascii=False,indent=2,allow_nan=False))
    if a.cmd=="health" and not result["healthy"]: return 1
    if a.cmd=="preflight" and (not result["linux"] or not result["python_supported"]): return 1
    return 0

if __name__=="__main__":
    raise SystemExit(main())
