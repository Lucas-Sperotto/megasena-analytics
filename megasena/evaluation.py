"""Walk-forward evaluation and financial scenarios; no live betting."""
import csv
import hashlib
import json
import math
import random
from collections import Counter
from decimal import Decimal, InvalidOperation
from statistics import mean, pstdev
from .analysis import STRATEGIES, generate, probability, TOTAL

def cents(value):
    try:
        d=Decimal(str(value))
        if not d.is_finite() or d<0 or d!=d.quantize(Decimal("0.01")):
            raise ValueError("Valor monetário inválido")
        return int(d*100)
    except (InvalidOperation, ValueError, TypeError) as exc:
        raise ValueError("Use reais com ponto decimal e até duas casas") from exc

def read_finance(path):
    result={}
    with open(path,encoding="utf-8-sig",newline="") as handle:
        reader=csv.DictReader(handle)
        if not {"contest","cost","prize4","prize5","prize6"}<=set(reader.fieldnames or []):
            raise ValueError("CSV requer contest,cost,prize4,prize5,prize6")
        for r in reader:
            n=int(r["contest"]); cost=cents(r["cost"])
            prizes={k:cents(r[f"prize{k}"]) for k in (4,5,6)}
            if n<1 or n in result or cost<=0:
                raise ValueError("Concurso duplicado/inválido ou custo não positivo")
            result[n]=(cost,prizes)
    return result

def expected_payout(prizes):
    return sum(probability(k)*prizes[k] for k in (4,5,6))

def ticket_score(portfolio,draw,finance=None):
    hits=Counter(len(set(g)&draw) for g in portfolio)
    wins=sum(hits[k] for k in (4,5,6))
    result={"mean_hits":sum(k*v for k,v in hits.items())/len(portfolio),
            "any4plus":int(wins>0),"winning_ticket_rate":wins/len(portfolio),
            "hits":{k:hits[k] for k in range(7)}}
    if finance is not None:
        cost,prizes=finance
        gross=sum(hits[k]*prizes[k] for k in (4,5,6)); spent=cost*len(portfolio)
        result.update(cost=spent,gross=gross,profit=gross-spent,
                      loss=int(gross<spent),expected_gross=len(portfolio)*expected_payout(prizes))
    return result

def quantile(values,q):
    data=sorted(values); pos=(len(data)-1)*q; i=int(pos)
    return data[i]+(data[min(i+1,len(data)-1)]-data[i])*(pos-i)

def block_interval(values,reps,block,seed):
    n=len(values)
    if n<2 or not 1<=block<=n or reps<1:
        raise ValueError("Bootstrap requer >=2 concursos e bloco válido")
    rng=random.Random(seed); samples=[]
    for _ in range(reps):
        total=0.0; used=0
        while used<n:
            start=rng.randrange(n); size=min(block,n-used)
            total+=sum(values[(start+j)%n] for j in range(size)); used+=size
        samples.append(total/n)
    return [quantile(samples,.025),quantile(samples,.975)]

def dataset_digest(rows):
    return hashlib.sha256(json.dumps(rows,ensure_ascii=False,separators=(",",":")).encode()).hexdigest()

def evaluate(rows,start,end,games,seeds,reps=399,block=10,bootstrap_seed=2026,
             strategies=STRATEGIES,finance=None):
    if [r[0] for r in rows]!=list(range(1,len(rows)+1)):
        raise ValueError("Histórico contínuo desde concurso 1 requerido")
    if not 2<=start<end<=len(rows):
        raise ValueError("Intervalo de teste requer treino e >=2 concursos")
    if not seeds or len(set(seeds))!=len(seeds) or len(seeds)>100:
        raise ValueError("Informe 1..100 sementes distintas")
    if not 1<=games<=1000 or not 1<=block<=end-start+1 or reps<1:
        raise ValueError("Jogos, bloco ou réplicas inválidos")
    if "uniform" not in strategies or len(set(strategies))!=len(strategies) or not set(strategies)<=set(STRATEGIES):
        raise ValueError("Estratégias distintas e baseline uniform obrigatório")
    if finance is not None:
        missing=[i for i in range(start,end+1) if i not in finance]
        if missing: raise ValueError(f"Dados econômicos ausentes: {missing[:10]}")
    history=[r[2] for r in rows[:end]]
    metrics=("mean_hits","any4plus","winning_ticket_rate")
    if finance is not None: metrics+=("loss","profit")
    per_strategy={}
    for strategy in strategies:
        values={m:[] for m in metrics}; hist=Counter(); runs=[]
        for i in range(start-1,end):
            results=[]; draw=set(history[i])
            for seed in seeds:
                rng=random.Random(f"v03:{seed}:{i+1}")
                portfolio=generate(history[:i],games,strategy,rng)
                results.append(ticket_score(portfolio,draw,None if finance is None else finance[i+1]))
            runs.append(results)
            for m in metrics: values[m].append(mean(r[m] for r in results))
            for r in results: hist.update(r["hits"])
        seed_results=[]
        for j,seed in enumerate(seeds):
            sr=[r[j] for r in runs]
            item={"seed":seed,**{m:mean(r[m] for r in sr) for m in metrics}}
            if finance is not None:
                cost=sum(r["cost"] for r in sr); gross=sum(r["gross"] for r in sr)
                item.update(cost_cents=cost,gross_cents=gross,roi=(gross-cost)/cost)
            seed_results.append(item)
        result={"metrics":{m:{"estimate":mean(v),"ci95_block":block_interval(v,reps,block,bootstrap_seed),
                              "degenerate_observed":min(v)==max(v)} for m,v in values.items()},
                "seed_results":seed_results,"hits":{k:hist[k] for k in range(7)},
                "tickets":sum(hist.values())}
        if finance is not None:
            cost=sum(r["cost"] for group in runs for r in group)
            gross=sum(r["gross"] for group in runs for r in group)
            expected=sum(r["expected_gross"] for group in runs for r in group)
            result["financial"]={"cost_cents":cost,"gross_cents":gross,"net_cents":gross-cost,
                                  "roi":(gross-cost)/cost,"conditional_expected_roi":(expected-cost)/cost,
                                  "seed_roi_sd":pstdev(r["roi"] for r in seed_results),
                                  "profit_metric_unit":"cents per contest per seed"}
        per_strategy[strategy]=(result,values)
    baseline=per_strategy["uniform"][1]
    for strategy,(result,values) in per_strategy.items():
        result["paired_vs_uniform"]={}
        if strategy=="uniform": continue
        for m in metrics:
            diff=[a-b for a,b in zip(values[m],baseline[m])]
            result["paired_vs_uniform"][m]={"difference":mean(diff),
                    "ci95_block":block_interval(diff,reps,block,bootstrap_seed),
                    "degenerate_observed":min(diff)==max(diff)}
    return {"version":"0.3","start":start,"end":end,"training_initial":start-1,
            "dataset_sha256":dataset_digest(rows[:end]),"games":games,"seeds":list(seeds),
            "finance_sha256":None if finance is None else dataset_digest([(i,finance[i]) for i in range(start,end+1)]),
            "bootstrap":{"reps":reps,"block":block,"seed":bootstrap_seed,"unit":"contest"},
            "null":{"mean_hits":.6,"winning_ticket_rate":sum(probability(k) for k in (4,5,6)),
                    "jackpot_per_contest":games/TOTAL},
            "finance_enabled":finance is not None,
            "strategies":{k:v[0] for k,v in per_strategy.items()},
            "notes":["Exploratory pointwise intervals, not multiplicity-adjusted.",
                     "Seeds share historical draws; averaged within contest.",
                     "Degenerate intervals cannot exclude unseen rare events.",
                     "Financial outcomes conditional on historical payouts, not counterfactual prize sharing or forecasts."]}

def scenario(cost,prize4,prize5,prize6):
    c=cents(cost)
    if c<=0: raise ValueError("Custo deve ser positivo")
    prizes={4:cents(prize4),5:cents(prize5),6:cents(prize6)}
    ev=expected_payout(prizes)
    variance=sum(probability(k)*(prizes.get(k,0)-ev)**2 for k in range(7))
    return {"cost_cents":c,"prizes_cents":prizes,"expected_gross_cents":ev,
            "expected_net_cents":ev-c,"expected_roi":(ev-c)/c,"net_sd_cents":math.sqrt(variance),
            "loss_probability":sum(probability(k) for k in range(7) if prizes.get(k,0)<c),
            "note":"Fixed hypothetical payouts, one ticket; not a forecast."}
