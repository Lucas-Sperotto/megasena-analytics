"""Calibrated null tests and multiple comparison control."""
from collections import Counter
from itertools import combinations
from math import exp, lgamma, log, log1p, comb
import random
from .analysis import UNIVERSE, probability

def adjust(pvalues,method="holm"):
    if method not in ("holm","bh") or any(not 0<=p<=1 for p in pvalues.values()):
        raise ValueError("Método ou valor-p inválido")
    ordered=sorted(pvalues,key=pvalues.get)
    m=len(ordered); out={}
    if method=="holm":
        previous=0.0
        for i,k in enumerate(ordered):
            previous=max(previous,min(1.0,(m-i)*pvalues[k]))
            out[k]=previous
    else:
        previous=1.0
        for i in range(m-1,-1,-1):
            k=ordered[i]; previous=min(previous,m*pvalues[k]/(i+1))
            out[k]=previous
    return out

def binomial_pvalues(n,p):
    # Probability-ordering exact two-sided binomial test; log PMF avoids overflow.
    if n<1 or not 0<p<1:
        raise ValueError("n e p inválidos")
    logs=[lgamma(n+1)-lgamma(k+1)-lgamma(n-k+1)+k*log(p)+(n-k)*log1p(-p) for k in range(n+1)]
    mx=max(logs)
    weights=[exp(v-mx) for v in logs]
    denominator=sum(weights)
    order=sorted(range(n+1),key=logs.__getitem__)
    out=[0.0]*(n+1); running=0.0; i=0
    while i<len(order):
        j=i+1
        while j<len(order) and abs(logs[order[j]]-logs[order[i]])<1e-9:
            j+=1
        running+=sum(weights[order[t]] for t in range(i,j))
        for t in range(i,j): out[order[t]]=min(1.0,running/denominator)
        i=j
    return out

def metrics(draws):
    n=len(draws)
    counts=Counter(x for d in draws for x in d)
    marginal=sum((counts[x]-n/10)**2/(n/10) for x in UNIVERSE)
    overlap=Counter(min(4,len(a&b)) for a,b in zip(draws,draws[1:]))
    expected=[(n-1)*probability(k) for k in range(4)]
    expected.append((n-1)*sum(probability(k) for k in range(4,7)))
    serial=sum((overlap[k]-expected[k])**2/expected[k] for k in range(5))
    # Maximum centered lag-1 occurrence count over all 60 numbers.
    same=Counter(x for a,b in zip(draws,draws[1:]) for x in a&b)
    lag=max(abs(same[x]-(n-1)*0.01) for x in UNIVERSE)
    return {"uniformity":marginal,"overlap_distribution":serial,"max_lag1":lag}

def infer(history,reps=999,seed=42):
    draws=[set(d) for d in history]; n=len(draws)
    if n<2 or reps<1:
        raise ValueError("São necessários dois concursos e réplicas positivas")
    observed=metrics(draws); exceed=Counter()
    rng=random.Random(seed)
    for _ in range(reps):
        sample=[set(rng.sample(UNIVERSE,6)) for _ in range(n)]
        for k,v in metrics(sample).items(): exceed[k]+=v>=observed[k]
    p={k:(exceed[k]+1)/(reps+1) for k in observed}
    corrected=adjust(p)
    f=Counter(x for d in draws for x in d)
    pair=Counter(c for d in draws for c in combinations(sorted(d),2))
    def family(counts,keys,expected):
        table=binomial_pvalues(n,expected)
        raw={k:table[counts[k]] for k in keys}
        holm=adjust(raw); bh=adjust(raw,"bh")
        return [{"key":k,"count":counts[k],"expected":n*expected,"p":raw[k],"holm":holm[k],"bh_exploratory":bh[k]} for k in keys]
    return {"protocol_version":"overlap-pooled-v2","overlap_bins":["0","1","2","3","4+"],"draws":n,"replicates":reps,"seed":seed,"resolution":1/(reps+1),
            "global_tests":{k:{"statistic":v,"p":p[k],"holm":corrected[k]} for k,v in observed.items()},
            "numbers":family(f,list(UNIVERSE),0.1),
            "pairs":family(pair,list(combinations(UNIVERSE,2)),comb(6,2)/comb(60,2)),
            "note":"Holm por família; BH exploratório sob dependência não verificada. Não rejeitar H0 não prova aleatoriedade."}
