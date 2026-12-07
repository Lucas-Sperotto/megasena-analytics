"""Local, bounded, restartable scientific experiment orchestration (Linux)."""
import hashlib
import json
import os
import platform
import re
import signal
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import time
from contextlib import closing, contextmanager
from datetime import datetime, timezone
from pathlib import Path
from .data import load
from .evaluation import dataset_digest
from . import __version__

ROOT=Path(__file__).resolve().parent.parent
RUN_ID=re.compile(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,63}\Z")
MAX_OUTPUT=24*1024*1024
STAGES=("statistics","inference","evaluation","optimization","simulation","ml")
DEFAULT={"stages":["statistics","inference","evaluation","optimization","simulation","ml"],
         "seed":42,"audit_reps":199,"bootstrap_reps":199,"test_contests":50,
         "games":5,"candidates":60,"iterations":10,"trials":100000,"workers":1,
         "timeout_seconds":1800,"ml_models":["uniform","bayes"]}

def now():
    return datetime.now(timezone.utc).isoformat()

def digest(path):
    h=hashlib.sha256()
    with Path(path).open("rb") as f:
        for part in iter(lambda:f.read(1024*1024),b""): h.update(part)
    return h.hexdigest()

def canonical(obj):
    return json.dumps(obj,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False)

def atomic_write(path,data):
    path=Path(path); path.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as f:
        temp=Path(f.name)
        try:
            f.write(data); f.flush(); os.fsync(f.fileno())
            os.replace(temp,path)
        finally: temp.unlink(missing_ok=True)

def write_json(path,obj):
    atomic_write(path,(json.dumps(obj,indent=2,ensure_ascii=False,allow_nan=False)+"\n").encode())

def config(path=None):
    obj=dict(DEFAULT)
    if path:
        with open(path,encoding="utf-8") as handle: custom=json.load(handle)
        if not isinstance(custom,dict) or set(custom)-set(DEFAULT):
            raise ValueError("Configuração contém campos desconhecidos")
        obj.update(custom)
    return validate_config(obj)

def validate_config(obj):
    if not isinstance(obj,dict) or set(obj)!=set(DEFAULT): raise ValueError("Configuração inválida")
    stages=obj["stages"]
    if not isinstance(stages,list) or not stages or any(s not in STAGES for s in stages) or len(set(stages))!=len(stages):
        raise ValueError("Etapas inválidas ou duplicadas")
    limits={"seed":(0,2**32-1),"audit_reps":(1,10000),"bootstrap_reps":(1,10000),
            "test_contests":(2,500),"games":(1,30),"candidates":(1,5000),"iterations":(1,1000),
            "trials":(1,1000000000),"workers":(1,16),"timeout_seconds":(1,14400)}
    for k,(lo,hi) in limits.items():
        if type(obj[k])!=int or not lo<=obj[k]<=hi: raise ValueError(f"Limite inválido: {k}")
    if obj["games"]>obj["candidates"]: raise ValueError("Mais jogos que candidatos")
    from .ml import MODELS
    m=obj["ml_models"]
    if not isinstance(m,list) or not m or "uniform" not in m or any(x not in MODELS for x in m) or len(set(m))!=len(m):
        raise ValueError("Modelos inválidos; referência uniforme obrigatória")
    return obj

@contextmanager
def lock(path):
    import fcntl
    path=Path(path); path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("a+b") as handle:
        try: fcntl.flock(handle,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError as exc: raise RuntimeError("Outro pipeline está em execução") from exc
        yield

def code_identity():
    """Hash source files, even if git unavailable or working tree dirty."""
    files=sorted((ROOT/"megasena").glob("*.py"))
    payload=[(p.name,digest(p)) for p in files]
    try: commit=subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True,stderr=subprocess.DEVNULL).strip()
    except (OSError,subprocess.CalledProcessError): commit=None
    from importlib.metadata import version,PackageNotFoundError
    packages={}
    for name in ("numpy","scipy","scikit-learn","xgboost","torch","openpyxl","defusedxml","pyarrow","joblib","threadpoolctl"):
        try: packages[name]=version(name)
        except PackageNotFoundError: pass
    return {"version":__version__,"git":commit,"source_sha256":hashlib.sha256(canonical(payload).encode()).hexdigest(),
            "python":sys.version,"platform":platform.platform(),"packages":packages}

def snapshot(source,dest):
    source=Path(source).resolve(); dest=Path(dest)
    if dest.exists(): raise FileExistsError(dest)
    with tempfile.TemporaryDirectory(dir=dest.parent) as folder:
        tmp=Path(folder)/"snapshot.sqlite"
        with closing(sqlite3.connect(source.as_uri()+"?mode=ro",uri=True,timeout=10)) as src, closing(sqlite3.connect(tmp)) as dst:
            src.backup(dst)
            dst.execute("PRAGMA journal_mode=DELETE")
            rows=load(dst)
        os.replace(tmp,dest)
    return rows

def snapshot_rows(path):
    with closing(sqlite3.connect(Path(path).resolve().as_uri()+"?mode=ro",uri=True)) as db:
        db.execute("PRAGMA query_only=ON")
        return load(db)

def commands(c,end):
    start=max(41,end-c["test_contests"]+1)
    block=min(10,end-start+1)
    if end<42 and set(c["stages"])&{"evaluation","ml"}:
        raise ValueError("Histórico mínimo de 42 concursos para avaliação/ML")
    if end<2 and "inference" in c["stages"]: raise ValueError("Inferência exige dois concursos")
    seed=str(c["seed"]); reps=str(c["bootstrap_reps"])
    return {
        "statistics":["report","--audit-reps",str(c["audit_reps"]),"--seed",seed],
        "inference":["infer","--reps",str(c["audit_reps"]),"--seed",seed],
        "evaluation":["evaluate","--start",str(start),"--end",str(end),"--games",str(c["games"]),"--seeds",seed,str(c["seed"]+1),str(c["seed"]+2),"--bootstrap-reps",reps,"--block",str(block)],
        "optimization":["optimize","--games",str(c["games"]),"--candidates",str(c["candidates"]),"--iterations",str(c["iterations"]),"--method","compare","--seed",seed],
        "simulation":["simulate","--trials",str(c["trials"]),"--workers",str(c["workers"]),"--seed",seed],
        "ml":["ml","--start",str(start),"--end",str(end),"--models",*c["ml_models"],"--seed",seed,"--bootstrap-reps",reps,"--block",str(block)]}

def run_stage(args,db,output,log,timeout,workers):
    """No shell, bounded runtime and output; terminate entire local process group."""
    env=os.environ.copy()
    env.update(OMP_NUM_THREADS=str(workers),OPENBLAS_NUM_THREADS=str(workers),
               MKL_NUM_THREADS=str(workers),NUMEXPR_NUM_THREADS=str(workers))
    with tempfile.TemporaryDirectory(dir=Path(output).parent) as folder:
        stage_db=Path(folder)/"stage.sqlite"
        shutil.copyfile(db,stage_db)
        command=[sys.executable,"-m","megasena","--db",str(stage_db),*args]
        out=Path(folder)/"stdout"; err=Path(folder)/"stderr"
        with out.open("wb") as stdout,err.open("wb") as stderr:
            proc=subprocess.Popen(command,cwd=ROOT,env=env,stdout=stdout,stderr=stderr,start_new_session=True)
            deadline=time.monotonic()+timeout
            try:
                while proc.poll() is None:
                    if time.monotonic()>deadline: raise TimeoutError("Etapa excedeu tempo")
                    if out.stat().st_size>MAX_OUTPUT or err.stat().st_size>MAX_OUTPUT: raise RuntimeError("Saída excedeu limite")
                    time.sleep(.2)
                if proc.returncode: raise RuntimeError(f"Etapa retornou código {proc.returncode}")
            except BaseException:
                try: os.killpg(proc.pid,signal.SIGTERM)
                except ProcessLookupError: pass
                try: proc.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    os.killpg(proc.pid,signal.SIGKILL); proc.wait()
                raise
            finally:
                with err.open("rb") as handle: atomic_write(log,handle.read(MAX_OUTPUT))
        if out.stat().st_size>MAX_OUTPUT: raise ValueError("Relatório excedeu limite")
        raw=out.read_bytes()
        value=json.loads(raw)
        if not isinstance(value,dict): raise ValueError("Relatório precisa ser objeto JSON")
        canonical(value)
        atomic_write(output,raw)

def validate_id(run_id):
    if not isinstance(run_id,str) or not RUN_ID.fullmatch(run_id):
        raise ValueError("ID de execução inválido")
    return run_id

def read_manifest(path):
    with open(path,encoding="utf-8") as f: return json.load(f)

def pipeline(db,run_id,settings=None,root="data/experiments",reports="reports",resume=False):
    validate_id(run_id)
    root=Path(root).resolve(); reports=Path(reports).resolve()
    with lock(root/".pipeline.lock"):
        directory=root/run_id; manifest_path=directory/"manifest.json"
        identity=code_identity()
        if resume:
            m=read_manifest(manifest_path)
            if settings is not None and settings!=m["config"]: raise ValueError("Configuração mudou; use novo ID")
            if identity!=m["code"]: raise ValueError("Código/ambiente mudou; use novo ID")
            c=validate_config(m["config"]); snap=directory/"snapshot.sqlite"
            if m["run_id"]!=run_id or set(m["stages"])!=set(c["stages"]): raise ValueError("Manifesto inconsistente")
            if digest(snap)!=m["snapshot_sha256"]: raise ValueError("Snapshot alterado")
            rows=snapshot_rows(snap)
            if dataset_digest(rows)!=m["dataset_sha256"]: raise ValueError("Histórico alterado")
        else:
            c=validate_config(settings) if settings is not None else config()
            directory.mkdir(parents=False,exist_ok=False)
            snap=directory/"snapshot.sqlite"; rows=snapshot(db,snap)
            commands(c,len(rows))
            m={"run_id":run_id,"version":"0.8","created":now(),"code":identity,"config":c,
               "dataset_sha256":dataset_digest(rows),"snapshot_sha256":digest(snap),"last_contest":len(rows),
               "state":"running","stages":{s:{"state":"pending","attempts":0} for s in c["stages"]}}
            write_json(manifest_path,m)
        plan=commands(c,len(rows)); reports.mkdir(parents=True,exist_ok=True)
        m["state"]="running"; m.pop("finished",None); write_json(manifest_path,m)
        for stage in c["stages"]:
            record=m["stages"][stage]
            output=directory/(stage+".json"); public=reports/(run_id+"-"+stage+".json")
            if record["state"]=="complete":
                if not output.is_file() or digest(output)!=record["sha256"]:
                    record["state"]="pending"
                else:
                    atomic_write(public,output.read_bytes()); continue
            record.update(state="running",started=now(),attempts=record["attempts"]+1,args=plan[stage])
            record.pop("error",None); record.pop("sha256",None); record.pop("seconds",None)
            public.unlink(missing_ok=True); write_json(manifest_path,m)
            started=time.monotonic()
            try:
                run_stage(plan[stage],snap,output,directory/(stage+".log"),c["timeout_seconds"],c["workers"])
                if digest(snap)!=m["snapshot_sha256"]: raise ValueError("Snapshot alterado")
                sha=digest(output)
                atomic_write(public,output.read_bytes())
                record.update(state="complete",sha256=sha,seconds=time.monotonic()-started,finished=now())
            except BaseException as exc:
                record.update(state="failed",error=f"{type(exc).__name__}: {exc}",finished=now())
                m["state"]="failed"
                write_json(manifest_path,m); raise
            write_json(manifest_path,m)
        m["state"]="complete"; m["finished"]=now(); write_json(manifest_path,m)
        return m

def compare_runs(root,first,second):
    a,b=(read_manifest(Path(root)/validate_id(x)/"manifest.json") for x in (first,second))
    common=set(a["stages"])&set(b["stages"])
    return {"first":first,"second":second,"same_dataset":a["dataset_sha256"]==b["dataset_sha256"],
            "same_code":a["code"]==b["code"],"same_config":a["config"]==b["config"],
            "stages":{s:{"first":a["stages"][s]["state"],"second":b["stages"][s]["state"],
                          "same_output_sha256":a["stages"][s].get("sha256") is not None and a["stages"][s].get("sha256")==b["stages"][s].get("sha256"),
                          "first_seconds":a["stages"][s].get("seconds"),"second_seconds":b["stages"][s].get("seconds")} for s in sorted(common)},
            "note":"Hash equality compares byte-for-byte outputs, not statistical superiority."}
