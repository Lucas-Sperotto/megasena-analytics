"""Command line entry point."""
import argparse
import json
import os
import random
from contextlib import closing, nullcontext
import sqlite3
import sys
import subprocess
from .data import connect, read_only, load, sync, writer_lock
from .analysis import describe, audit, generate, coverage, backtest, simulate, STRATEGIES, TOTAL

def emit(result):
    from .provenance import provenance
    out=dict(result)
    out["provenance"]=provenance()
    print(json.dumps(out,ensure_ascii=False,indent=2,allow_nan=False))

def main():
    p = argparse.ArgumentParser(description="Mega-Sena Analytics: laboratório científico, sem apostas.")
    p.add_argument("--db",default=os.environ.get("MEGASENA_DB","data/draws.sqlite"))
    sub = p.add_subparsers(dest="cmd",required=True)
    s = sub.add_parser("sync"); s.add_argument("--delay",type=float,default=0.5); s.add_argument("--limit",type=int)
    r = sub.add_parser("report"); r.add_argument("--audit-reps",type=int,default=199); r.add_argument("--seed",type=int,default=42)
    g = sub.add_parser("generate"); g.add_argument("--games",type=int,default=10); g.add_argument("--strategy",choices=STRATEGIES,default="uniform"); g.add_argument("--seed",type=int,default=42)
    b = sub.add_parser("backtest"); b.add_argument("--start",type=int,default=101); b.add_argument("--games",type=int,default=10); b.add_argument("--seed",type=int,default=42)
    m = sub.add_parser("simulate"); m.add_argument("--trials",type=int,default=100000); m.add_argument("--workers",type=int,default=1); m.add_argument("--seed",type=int,default=42)
    w = sub.add_parser("serve"); w.add_argument("--port",type=int,default=8766); w.add_argument("--reports",default="reports")
    u = sub.add_parser("bulk"); u.add_argument("--file"); u.add_argument("--directory",default="data/sources")
    e = sub.add_parser("export"); e.add_argument("path")
    i = sub.add_parser("infer"); i.add_argument("--reps",type=int,default=999); i.add_argument("--seed",type=int,default=42)
    ev = sub.add_parser("evaluate"); ev.add_argument("--start",type=int,required=True); ev.add_argument("--end",type=int,required=True)
    ev.add_argument("--games",type=int,default=10); ev.add_argument("--seeds",type=int,nargs="+",default=[42,43,44])
    ev.add_argument("--bootstrap-reps",type=int,default=399); ev.add_argument("--block",type=int,default=10)
    ev.add_argument("--bootstrap-seed",type=int,default=2026); ev.add_argument("--finance")
    ev.add_argument("--strategies",nargs="+",choices=STRATEGIES,default=list(STRATEGIES))
    sc = sub.add_parser("scenario")
    for field in ("cost","prize4","prize5","prize6"): sc.add_argument("--"+field,required=True)
    from .optimization import METHODS
    opt = sub.add_parser("optimize")
    opt.add_argument("--numbers",type=int,nargs="+",default=list(range(1,61)))
    opt.add_argument("--games",type=int,default=10)
    opt.add_argument("--candidates",type=int,default=300)
    opt.add_argument("--weights",type=int,nargs=4,default=[0,0,1,1],metavar=("W2","W3","W4","W5"))
    opt.add_argument("--method",choices=METHODS,default="compare")
    opt.add_argument("--iterations",type=int,default=100)
    opt.add_argument("--seed",type=int,default=42)
    opt.add_argument("--seconds",type=int,default=30)
    opt.add_argument("--exact-probabilities",action="store_true")
    from .hpc import BACKENDS
    hp = sub.add_parser("hpc")
    hp.add_argument("--backends",nargs="+",choices=BACKENDS)
    hp.add_argument("--mode",choices=["simulate","enumerate"],default="simulate")
    hp.add_argument("--trials",type=int)
    hp.add_argument("--seed",type=int,default=42)
    hp.add_argument("--workers",type=int,default=2)
    hp.add_argument("--repeats",type=int,default=3)
    hp.add_argument("--timeout",type=int,default=3600)
    hp.add_argument("--launcher",choices=["mpirun","srun"],default="mpirun")
    from .ml import MODELS
    ml = sub.add_parser("ml")
    ml.add_argument("--start",type=int,required=True)
    ml.add_argument("--end",type=int,required=True)
    ml.add_argument("--models",nargs="+",choices=MODELS,default=["uniform","bayes","logistic"])
    ml.add_argument("--lookback",type=int,default=20)
    ml.add_argument("--refit",type=int,default=50)
    ml.add_argument("--train-window",type=int,default=500)
    ml.add_argument("--seed",type=int,default=42)
    ml.add_argument("--epochs",type=int,default=5)
    ml.add_argument("--device",choices=("cpu","cuda","auto"),default="cpu")
    ml.add_argument("--bootstrap-reps",type=int,default=399)
    ml.add_argument("--block",type=int,default=10)
    an = sub.add_parser("anomaly")
    an.add_argument("--start",type=int,required=True)
    an.add_argument("--end",type=int,required=True)
    an.add_argument("--train-window",type=int,default=500)
    an.add_argument("--seed",type=int,default=42)
    pl = sub.add_parser("pipeline")
    pl.add_argument("--id",required=True)
    pl.add_argument("--config")
    pl.add_argument("--root",default="data/experiments")
    pl.add_argument("--reports",default="reports")
    pl.add_argument("--resume",action="store_true")
    pc = sub.add_parser("compare-runs")
    pc.add_argument("first"); pc.add_argument("second")
    pc.add_argument("--root",default="data/experiments")
    au = sub.add_parser("audit-db")
    a = p.parse_args()
    if a.cmd == "audit-db":
        from .acceptance import audit_db
        emit(audit_db(a.db)); return
    if a.cmd == "pipeline":
        import signal
        from .pipeline import pipeline,config
        def terminate(signum,frame): raise InterruptedError("Pipeline interrompido")
        old=signal.signal(signal.SIGTERM,terminate)
        try:
            settings=config(a.config) if a.config or not a.resume else None
            emit(pipeline(a.db,a.id,settings,a.root,a.reports,a.resume)); return
        finally: signal.signal(signal.SIGTERM,old)
    if a.cmd == "compare-runs":
        from .pipeline import compare_runs
        emit(compare_runs(a.root,a.first,a.second)); return
    if a.cmd == "hpc":
        from .hpc import benchmark
        trials = a.trials if a.trials is not None else (TOTAL if a.mode=="enumerate" else 100000)
        backends=a.backends or (["c","cpp","openmp"] if trials>2_000_000 else ["python","c","cpp","openmp"])
        emit(benchmark(backends,a.mode,trials,a.seed,a.workers,a.repeats,a.timeout,launcher=a.launcher)); return
    if a.cmd == "optimize":
        from .optimization import optimize
        emit(optimize(a.numbers,a.games,a.candidates,a.weights,a.method,a.iterations,a.seed,a.seconds,a.exact_probabilities)); return
    if a.cmd == "scenario":
        from .evaluation import scenario
        emit(scenario(a.cost,a.prize4,a.prize5,a.prize6)); return
    if a.cmd == "simulate":
        emit(simulate(a.trials,a.workers,a.seed)); return
    if a.cmd == "serve":
        from .web import serve
        serve(a.db,a.port,a.reports); return
    writing=a.cmd in ("sync","bulk")
    # Acquire before opening the writable database or accessing the API.
    with (writer_lock(a.db) if writing else nullcontext()), closing(
            connect(a.db) if writing else read_only(a.db)) as db:
        if a.cmd == "sync":
            if a.limit is not None and a.limit < 1: p.error("--limit deve ser positivo")
            out = sync(db,a.delay,a.limit)
        elif a.cmd == "bulk":
            from .bulk import download, import_workbook
            out = import_workbook(db,a.file or download(a.directory))
        elif a.cmd == "export":
            from .bulk import export
            out = export(db,a.path)
        else:
            rows = load(db); history = [r[2] for r in rows]
            if a.cmd == "report":
                out = describe(history); out["uniformity"] = audit(history,a.audit_reps,a.seed); out["last_contest"] = rows[-1][0]
            elif a.cmd == "generate":
                portfolio = generate(history,a.games,a.strategy,random.Random(a.seed))
                out = {"strategy":a.strategy,"seed":a.seed,"last_contest":rows[-1][0],"games":portfolio,"coverage":coverage(portfolio),"jackpot_probability":len(portfolio)/TOTAL,"note":"Carteiras experimentais; nenhuma vantagem preditiva demonstrada."}
            elif a.cmd == "infer":
                from .inference import infer
                out = infer(history,a.reps,a.seed)
            elif a.cmd == "evaluate":
                from .evaluation import evaluate,read_finance
                out = evaluate(rows,a.start,a.end,a.games,a.seeds,a.bootstrap_reps,a.block,a.bootstrap_seed,
                               a.strategies,read_finance(a.finance) if a.finance else None)
            elif a.cmd == "ml":
                from .ml import evaluate_ml
                out = evaluate_ml(rows,a.start,a.end,a.models,a.lookback,a.refit,a.train_window,a.seed,a.epochs,a.bootstrap_reps,a.block,device=a.device)
            elif a.cmd == "anomaly":
                from .ml import anomaly
                out = anomaly(rows,a.start,a.end,a.train_window,a.seed)
            else:
                out = backtest(rows,a.start,a.games,a.seed)
    emit(out)

if __name__ == "__main__":
    try:
        main()
    except (ValueError,RuntimeError,OSError,sqlite3.Error,KeyError,TypeError,subprocess.SubprocessError) as exc:
        print(f"Erro: {exc}",file=sys.stderr)
        raise SystemExit(1) from None
