"""Experimental marginal probability models; strictly chronological evaluation."""
import hashlib
import json
import math
import os
from statistics import mean
from .evaluation import block_interval, dataset_digest

MODELS=("uniform","bayes","logistic","forest","mlp","xgboost","lstm","gru","transformer","ensemble")
CLASSICAL=("logistic","forest","mlp","xgboost")
DEEP=("lstm","gru","transformer")
ENSEMBLE=("bayes","logistic","forest")
EPS=1e-7

def validate_history(history):
    for d in history:
        if len(d)!=6 or len(set(d))!=6 or any(type(n)!=int or not 1<=n<=60 for n in d):
            raise ValueError("Sorteio inválido")

def features(history,lookback=20,include_sequences=True):
    """Row t uses only draws with index < t. Last row forecasts t=len(history)."""
    if not 2<=lookback<=100:
        raise ValueError("Lookback: 2..100")
    validate_history(history)
    history=[set(d) for d in history]
    counts=[0]*60; last=[-1]*60
    windows=sorted(set((5,20,lookback)))
    rolling={w:[0]*60 for w in windows}
    result=[]; sequences=[]; targets=[]
    for t in range(len(history)+1):
        row=[]
        for j in range(60):
            n=j+1
            row.append([(counts[j]+1)/(t+10),
                         *[(rolling[w][j]+1)/(min(t,w)+10) for w in windows],
                         math.log1p(t-1-last[j])/5,
                         float(t>0 and n in history[t-1]),
                         n/60,float(n%2==0)])
        result.append(row)
        if include_sequences:
            # Shared bool objects avoid allocating millions of individual floats.
            sequences.append([[i>=0 and n in history[i] for n in range(1,61)] for i in range(t-lookback,t)])
        if t==len(history): break
        targets.append([int(n in history[t]) for n in range(1,61)])
        for n in history[t]:
            j=n-1; counts[j]+=1; last[j]=t
            for w in windows: rolling[w][j]+=1
        for w in windows:
            if t>=w:
                for n in history[t-w]: rolling[w][n-1]-=1
    return result,sequences,targets

def normalize(raw):
    """Shift log odds so sum of marginal probabilities is exactly six (numeric tolerance)."""
    if len(raw)!=60 or any(not math.isfinite(float(p)) or not 0<=p<=1 for p in raw):
        raise ValueError("Probabilidades inválidas")
    logits=[math.log(max(EPS,min(1-EPS,p))/(1-max(EPS,min(1-EPS,p)))) for p in raw]
    def sigmoid(x): return 1/(1+math.exp(-x))
    lo,hi=-60.,60.
    for _ in range(70):
        mid=(lo+hi)/2
        if sum(sigmoid(x+mid) for x in logits)>6: hi=mid
        else: lo=mid
    return [sigmoid(x+(lo+hi)/2) for x in logits]

def score(p,y):
    if len(p)!=60 or len(y)!=60 or abs(sum(p)-6)>1e-8 or any(not 0<=x<=1 for x in p) or sum(y)!=6 or any(x not in (0,1) for x in y):
        raise ValueError("Vetores inválidos")
    brier=mean((x-z)**2 for x,z in zip(p,y))
    logloss=-mean(z*math.log(max(EPS,min(1-EPS,x)))+(1-z)*math.log1p(-max(EPS,min(1-EPS,x))) for x,z in zip(p,y))
    return {"brier":brier,"log_loss":logloss}

def classical_fit(name,x,y,seed,device="cpu"):
    try:
        import numpy as np
        from sklearn.ensemble import RandomForestClassifier
        from sklearn.linear_model import LogisticRegression
        from sklearn.neural_network import MLPClassifier
        from sklearn.pipeline import make_pipeline
        from sklearn.preprocessing import StandardScaler
    except ImportError as exc:
        raise RuntimeError("Instale requirements-ml.txt") from exc
    if name=="logistic":
        model=make_pipeline(StandardScaler(),LogisticRegression(max_iter=300,random_state=seed))
    elif name=="forest":
        model=RandomForestClassifier(n_estimators=60,max_depth=6,min_samples_leaf=20,n_jobs=1,random_state=seed)
    elif name=="mlp":
        model=make_pipeline(StandardScaler(),MLPClassifier(hidden_layer_sizes=(32,),max_iter=100,random_state=seed))
    elif name=="xgboost":
        try: from xgboost import XGBClassifier
        except ImportError as exc: raise RuntimeError("Instale requirements-xgboost.txt") from exc
        model=XGBClassifier(n_estimators=60,max_depth=3,learning_rate=.05,n_jobs=1,random_state=seed,verbosity=0,
                            tree_method="hist",device=device)
    else: raise ValueError("Modelo inválido")
    x=np.asarray(x,dtype=float).reshape(-1,len(x[0][0]))
    y=np.asarray(y,dtype=int).reshape(-1)
    model.fit(x,y)
    if name=="xgboost" and device=="cuda":
        actual=json.loads(model.get_booster().save_config())["learner"]["generic_param"]["device"]
        if not actual.startswith("cuda"):
            raise RuntimeError(f"XGBoost não treinou em CUDA: {actual}")
    return model

def classical_predict(model,x):
    return model.predict_proba(x)[:,1].tolist()

def raw_prediction(name,t,rows,sequences,targets,models):
    if name=="uniform": return [.1]*60
    if name=="bayes": return [row[0] for row in rows[t]]
    if name in CLASSICAL: return classical_predict(models[name],rows[t])
    if name in DEEP:
        from .ml_deep import predict
        return predict(models[name],sequences[t])
    raise ValueError("Modelo inválido")

def calibration(probabilities,targets):
    bins=[{"count":0,"sum_p":0.,"sum_y":0} for _ in range(10)]
    for p,y in zip(probabilities,targets):
        for a,b in zip(p,y):
            v=bins[min(9,int(a*10))]
            v["count"]+=1; v["sum_p"]+=a; v["sum_y"]+=b
    out=[]
    for i,v in enumerate(bins):
        n=v["count"]
        out.append({"lower":i/10,"upper":(i+1)/10,"count":n,
                    "mean_probability":v["sum_p"]/n if n else None,
                    "observed_frequency":v["sum_y"]/n if n else None})
    return out

def resolve_device(device):
    """Resolve the requested accelerator; explicit CUDA never falls back silently."""
    if device not in ("cpu","cuda","auto"):
        raise ValueError("Dispositivo inválido")
    if device=="cpu":
        return "cpu"
    os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG",":4096:8")
    try:
        import torch
    except ImportError as exc:
        if device=="auto": return "cpu"
        raise RuntimeError("CUDA requer PyTorch com suporte à GPU") from exc
    if torch.cuda.is_available():
        return "cuda"
    if device=="auto": return "cpu"
    raise RuntimeError("CUDA solicitado, mas GPU indisponível")

def evaluate_ml(rows,start,end,models=("uniform","bayes","logistic"),lookback=20,
                refit=50,train_window=500,seed=42,epochs=5,reps=399,block=10,device="cpu"):
    if [r[0] for r in rows]!=list(range(1,len(rows)+1)):
        raise ValueError("Histórico contínuo necessário")
    if not 2<=lookback<=100 or not lookback+21<=start<end<=len(rows):
        raise ValueError("Janela inválida: lookback + 20 concursos de treino e >=2 de teste")
    if not models or "uniform" not in models or len(set(models))!=len(models) or not set(models)<=set(MODELS):
        raise ValueError("Modelos distintos e uniforme obrigatório")
    if not 1<=refit<=1000 or not 20<=train_window<=5000 or not 0<=seed<2**32 or not 1<=epochs<=100 or not 1<=block<=end-start+1 or not 1<=reps<=10000:
        raise ValueError("Parâmetros de treinamento inválidos")
    history=[r[2] for r in rows[:end]]
    required=set(models)
    if "ensemble" in required: required.update(ENSEMBLE)
    selected=resolve_device(device)
    training_devices={name:(selected if name in DEEP or name=="xgboost" else "cpu")
                      for name in required if name in CLASSICAL or name in DEEP}
    accelerator=None
    if selected=="cuda":
        import torch
        accelerator={"name":torch.cuda.get_device_name(0),
                     "compute_capability":list(torch.cuda.get_device_capability(0)),
                     "torch_cuda":torch.version.cuda}
    x,s,y=features(history,lookback,include_sequences=bool(required.intersection(DEEP)))
    fitted={}; pred={m:[] for m in models}; traces=[]; train_end=None
    for t in range(start-1,end):
        if train_end is None or t-train_end>=refit:
            first=max(lookback,t-train_window)
            if t-first<20: raise ValueError("Treinamento insuficiente")
            for name in sorted(required):
                if name in CLASSICAL:
                    if name=="xgboost":
                        fitted[name]=classical_fit(name,x[first:t],y[first:t],seed,device=training_devices[name])
                    else:
                        fitted[name]=classical_fit(name,x[first:t],y[first:t],seed)
                elif name in DEEP:
                    from .ml_deep import fit
                    fitted[name]=fit(name,s[first:t],y[first:t],seed,epochs,device=training_devices[name])
            train_end=t
            traces.append({"first_target_contest":first+1,"last_target_contest":t,
                           "first_forecast_contest":t+1})
        p={}
        for name in sorted(required-{"ensemble"}):
            p[name]=[.1]*60 if name=="uniform" else normalize(raw_prediction(name,t,x,s,y,fitted))
        if "ensemble" in models:
            p["ensemble"]=[mean(p[m][j] for m in ENSEMBLE) for j in range(60)]
        for name in models: pred[name].append(p[name])
    observed=y[start-1:end]
    base_scores=[score(p,v) for p,v in zip(pred["uniform"],observed)]
    out={}
    for name in models:
        scores=[score(p,v) for p,v in zip(pred[name],observed)]
        metrics={}
        for k in ("brier","log_loss"):
            delta=[a[k]-b[k] for a,b in zip(scores,base_scores)]
            metrics[k]={"mean":mean(a[k] for a in scores),
                        "delta_vs_uniform":mean(delta),
                        "delta_ci95_block":block_interval(delta,reps,block,seed),
                        "degenerate_observed":min(delta)==max(delta)}
        out[name]={"metrics":metrics,"calibration":calibration(pred[name],observed),
                   "forecasts":[{"contest":start+i,"probabilities":p} for i,p in enumerate(pred[name])]}
    return {"version":"0.6","dataset_sha256":dataset_digest(rows[:end]),"start":start,"end":end,
            "lookback":lookback,"refit":refit,"train_window":train_window,"seed":seed,"epochs":epochs,
            "bootstrap_reps":reps,"block":block,"training_trace":traces,"models":out,
            "device_requested":device,"device_resolved":selected,"training_devices":training_devices,
            "accelerator":accelerator,
            "notes":["Marginal probabilities only, not joint probabilities or winning combinations.",
                     "Scores average 60 binary events per contest; uncertainty uses contest blocks.",
                     "Intervals exploratory, not multiplicity-adjusted. Sum-to-six normalization is not a guarantee of calibration.",
                     "Bayes uses Beta(1,9) marginal prior and all prior draws; learned models use rolling window.",
                     "XGBoost training uses the recorded device; prediction with host arrays may incur transfers or fallback.",
                     "CPU and CUDA results need not be bit-identical.",
                     "No model selection on evaluation window or predictive edge claimed."]}

def anomaly(rows,start,end,train_window=500,seed=42):
    """Isolation Forest scored on realized draws, not a prediction."""
    if [r[0] for r in rows]!=list(range(1,len(rows)+1)) or not 21<=start<=end<=len(rows) or not 20<=train_window<=5000 or not 0<=seed<2**32:
        raise ValueError("Janela inválida")
    try: from sklearn.ensemble import IsolationForest
    except ImportError as exc: raise RuntimeError("Instale requirements-ml.txt") from exc
    history=[r[2] for r in rows[:end]]; validate_history(history)
    def vector(g):
        a=sorted(g)
        return [sum(a),a[-1]-a[0],sum(n%2==0 for n in a),
                sum(b-a==1 for a,b in zip(a,a[1:])),*[sum(i<=n<i+10 for n in a) for i in (1,11,21,31,41,51)]]
    x=[vector(g) for g in history]; result=[]
    for t in range(start-1,end):
        model=IsolationForest(n_estimators=40,random_state=seed,n_jobs=1)
        model.fit(x[max(0,t-train_window):t])
        result.append({"contest":t+1,"anomaly_score":-float(model.score_samples([x[t]])[0])})
    return {"start":start,"end":end,"seed":seed,"train_window":train_window,
            "dataset_sha256":dataset_digest(rows[:end]),"scores":result,
            "note":"Descriptive anomaly scores after observing draws, not p-values, evidence of fraud or forecasts."}
