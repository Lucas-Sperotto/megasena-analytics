"""Deterministic native experiment runner and cross-backend validation."""
import hashlib
import json
import math
import os
from pathlib import Path
import platform
import shutil
import subprocess
import time
import statistics

MASK=(1<<64)-1
TOTAL=math.comb(60,6)
MAX_TRIALS=10**12
BACKENDS=("python","c","cpp","openmp","mpi","cuda")
ROOT=Path(__file__).resolve().parent.parent

def mix64(x):
    x=((x^(x>>30))*0xbf58476d1ce4e5b9)&MASK
    x=((x^(x>>27))*0x94d049bb133111eb)&MASK
    return x^(x>>31)

def simulation_hit(seed,index):
    state=mix64(seed^mix64(index)); chosen=0; count=0; hits=0
    threshold=(1<<64)%60
    while count<6:
        state=(state+0x9e3779b97f4a7c15)&MASK
        r=mix64(state)
        if r<threshold: continue
        n=r%60; bit=1<<n
        if chosen&bit: continue
        chosen|=bit; count+=1; hits+=n<6
    return hits

def enumeration_hit(rank):
    start=0; hits=0
    for k in range(6,0,-1):
        for n in range(start,61-k):
            block=math.comb(59-n,k-1)
            if rank<block:
                hits+=n<6; start=n+1; break
            rank-=block
    return hits

def expected_histogram():
    return [math.comb(6,k)*math.comb(54,6-k) for k in range(7)]

def validate_input(mode,trials,seed):
    if mode not in ("simulate","enumerate") or not 1<=trials<=(TOTAL if mode=="enumerate" else MAX_TRIALS):
        raise ValueError("Modo ou quantidade inválida")
    if not 0<=seed<=MASK: raise ValueError("Seed deve caber em uint64")

def python_run(mode,trials,seed):
    validate_input(mode,trials,seed)
    if trials>2_000_000: raise ValueError("Referência Python limitada a dois milhões de índices")
    hist=[0]*7; start=time.perf_counter()
    for i in range(trials):
        k=enumeration_hit(i) if mode=="enumerate" else simulation_hit(seed,i)
        hist[k]+=1
    return {"backend":"python","mode":mode,"trials":trials,"seed":seed,"workers":1,
            "seconds":time.perf_counter()-start,"hits":hist}

def run(backend,mode,trials,seed,workers=2,timeout=3600,bin_dir=None,launcher="mpirun"):
    validate_input(mode,trials,seed)
    if backend not in BACKENDS or not 1<=workers<=1024 or not 1<=timeout<=86400:
        raise ValueError("Backend, workers ou timeout inválido")
    if backend=="python": return python_run(mode,trials,seed)
    directory=Path(bin_dir) if bin_dir else ROOT/"hpc/bin"
    binary=(directory/backend).resolve()
    if not binary.is_file(): raise RuntimeError(f"Compile backend {backend}: {binary}")
    command=[str(binary),mode,str(trials),str(seed)]
    env=os.environ.copy()
    if backend=="openmp": env.update(OMP_NUM_THREADS=str(workers),OMP_DYNAMIC="FALSE")
    if backend=="mpi":
        if launcher not in ("mpirun","srun"): raise ValueError("Launcher inválido")
        if not shutil.which(launcher): raise RuntimeError(f"Launcher ausente: {launcher}")
        command=[launcher,"-n",str(workers),*command]
    start=time.perf_counter()
    cp=subprocess.run(command,env=env,capture_output=True,text=True,timeout=timeout,check=True)
    wall=time.perf_counter()-start
    result=json.loads(cp.stdout)
    if (result.get("backend"),result.get("mode"),result.get("trials"),result.get("seed"))!=(backend,mode,trials,seed):
        raise RuntimeError("Metadados divergentes")
    hist=result.get("hits")
    if not isinstance(hist,list) or len(hist)!=7 or any(type(x)!=int or x<0 for x in hist) or sum(hist)!=trials:
        raise RuntimeError("Histograma inválido")
    if not math.isfinite(result["seconds"]) or result["seconds"]<0 or not isinstance(result.get("workers"),int) or result["workers"]<1:
        raise RuntimeError("Telemetria inválida")
    if mode=="enumerate" and trials==TOTAL and hist!=expected_histogram():
        raise RuntimeError("Enumeração completa diverge da distribuição exata")
    result["wall_seconds"]=wall
    result["binary_sha256"]=hashlib.sha256(binary.read_bytes()).hexdigest()
    return result

def benchmark(backends,mode,trials,seed,workers=2,repeats=3,timeout=3600,bin_dir=None,launcher="mpirun"):
    if not backends or len(set(backends))!=len(backends) or not 1<=repeats<=20:
        raise ValueError("Backends distintos; 1..20 repetições")
    reports={}; reference=None
    try: available=len(os.sched_getaffinity(0))
    except AttributeError: available=os.cpu_count()
    warnings=[]
    if available and workers>available and "openmp" in backends:
        warnings.append("OpenMP workers excedem CPUs disponíveis por afinidade")
    if "mpi" in backends:
        warnings.append("MPI: confirme slots e topologia; CPUs locais não descrevem toda a alocação multinó")
    for backend in backends:
        runs=[]
        for _ in range(repeats):
            r=run(backend,mode,trials,seed,workers,timeout,bin_dir,launcher)
            if reference is None: reference=r["hits"]
            if r["hits"]!=reference: raise RuntimeError(f"Histograma divergente: {backend}")
            runs.append(r)
        elapsed=statistics.median(r["seconds"] for r in runs)
        wall=statistics.median(r.get("wall_seconds",r["seconds"]) for r in runs)
        reports[backend]={"median_seconds":elapsed,"median_wall_seconds":wall,
                          "trials_per_second":trials/elapsed if elapsed>0 else None,"runs":runs}
    baseline="c" if "c" in reports else "cpp" if "cpp" in reports else backends[0]
    base=reports[baseline]["median_seconds"]
    for backend,r in reports.items():
        s=base/r["median_seconds"] if r["median_seconds"]>0 else None
        r["speedup_vs_baseline"]=s
        r["cpu_efficiency"]=None
        r["parallel_speedup"]=None
        if backend in ("openmp","mpi"):
            actual={v["workers"] for v in r["runs"]}
            if len(actual)!=1: raise RuntimeError("Quantidade de workers variou entre repetições")
            p=actual.pop()
            single=r["runs"] if p==1 else [run(backend,mode,trials,seed,1,timeout,bin_dir,launcher) for _ in range(repeats)]
            if any(v["hits"]!=reference or v["workers"]!=1 for v in single):
                raise RuntimeError("Baseline de um worker inválido")
            single_seconds=statistics.median(v["seconds"] for v in single)
            parallel_speedup=single_seconds/r["median_seconds"] if r["median_seconds"]>0 and single_seconds>0 else None
            r.update(single_worker_seconds=single_seconds,single_worker_runs=single,
                     parallel_speedup=parallel_speedup,
                     cpu_efficiency=parallel_speedup/p if parallel_speedup is not None else None)
    return {"version":"0.5","mode":mode,"trials":trials,"seed":seed,"baseline":baseline,
            "histogram_agreement":True,"hits":reference,"platform":platform.platform(),
            "processor":platform.processor(),"logical_cpus":os.cpu_count(),"available_local_cpus":available,"warnings":warnings,"protocol_version":"same-binary-scaling-v2","results":reports,
            "note":"Kernel and wall times differ; CUDA workers are launched threads, not CPU cores. Histogram equality is not proof of RNG independence."}
