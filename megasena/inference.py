"""Calibrated null tests and multiple comparison control."""
from collections import Counter
from itertools import combinations
from math import exp, expm1, fsum, lgamma, log, log1p, comb
import random
from .analysis import UNIVERSE, probability

def adjust(pvalues,method="holm"):
    if method not in ("holm","bh","by") or any(not 0<=p<=1 for p in pvalues.values()):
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
        factor=fsum(1/i for i in range(1,m+1)) if method=="by" else 1.0
        for i in range(m-1,-1,-1):
            k=ordered[i]; previous=min(previous,factor*m*pvalues[k]/(i+1))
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

def overlap_sensitivity(draws):
    """Seven-bin Pearson statistic and count of overlaps >=5, under iid uniform H0."""
    n=len(draws)-1
    if n<1:
        raise ValueError("São necessários dois concursos")
    counts=Counter(len(a&b) for a,b in zip(draws,draws[1:]))
    expected=[n*probability(k) for k in range(7)]
    statistic=sum((counts[k]-expected[k])**2/expected[k] for k in range(7))
    return statistic, counts[5]+counts[6], [counts[k] for k in range(7)], expected

def binomial_upper_tail(n,p,k):
    """P(Binomial(n,p)>=k); stable for the rare-overlap diagnostic."""
    if n<1 or not 0<p<1 or not 0<=k<=n:
        raise ValueError("Parâmetros binomiais inválidos")
    if k==0:
        return 1.0
    if k==1:
        return -expm1(n*log1p(-p))
    logs=[lgamma(n+1)-lgamma(j+1)-lgamma(n-j+1)+j*log(p)+(n-j)*log1p(-p)
          for j in range(k,n+1)]
    mx=max(logs)
    return min(1.0,exp(mx+log(fsum(exp(v-mx) for v in logs))))

def infer(history,reps=999,seed=42):
    draws=[set(d) for d in history]; n=len(draws)
    if n<2 or reps<1:
        raise ValueError("São necessários dois concursos e réplicas positivas")
    observed=metrics(draws); exceed=Counter()
    ungrouped, rare_count, overlap_counts, overlap_expected=overlap_sensitivity(draws)
    ungrouped_exceed=0
    rng=random.Random(seed)
    for _ in range(reps):
        sample=[set(rng.sample(UNIVERSE,6)) for _ in range(n)]
        for k,v in metrics(sample).items(): exceed[k]+=v>=observed[k]
        ungrouped_exceed+=overlap_sensitivity(sample)[0]>=ungrouped
    p={k:(exceed[k]+1)/(reps+1) for k in observed}
    corrected=adjust(p)
    rare_p=probability(5)+probability(6)
    expanded=dict(p,overlap_ungrouped=(ungrouped_exceed+1)/(reps+1),
                  overlap_at_least_five=binomial_upper_tail(n-1,rare_p,rare_count))
    expanded_holm=adjust(expanded)
    f=Counter(x for d in draws for x in d)
    pair=Counter(c for d in draws for c in combinations(sorted(d),2))
    def family(counts,keys,expected):
        table=binomial_pvalues(n,expected)
        raw={k:table[counts[k]] for k in keys}
        holm=adjust(raw); bh=adjust(raw,"bh"); by=adjust(raw,"by")
        return [{"key":k,"count":counts[k],"expected":n*expected,"p":raw[k],"holm":holm[k],"bh_exploratory":bh[k],"by":by[k]} for k in keys]
    return {"protocol_version":"overlap-pooled-v2","overlap_bins":["0","1","2","3","4+"],"draws":n,"replicates":reps,"seed":seed,"resolution":1/(reps+1),
            "global_tests":{k:{"statistic":v,"p":p[k],"holm":corrected[k]} for k,v in observed.items()},
            "sensitivity":{
                "protocol":"overlap-seven-bins-and-exact-tail-v1",
                "exploratory":True,
                "note":"Retrospective sensitivity; expanded Holm family of five tests, not a new confirmatory result. Joe rescaling is the same marginal test, not additional evidence.",
                "overlap_bins":list(range(7)),
                "observed_counts":overlap_counts,"expected_counts":overlap_expected,
                "joe_marginal":{"statistic":observed["uniformity"]*59/54,
                                "asymptotic_df":59,"p_monte_carlo":p["uniformity"]},
                "overlap_ungrouped":{"statistic":ungrouped,"p":expanded["overlap_ungrouped"]},
                "overlap_at_least_five":{"count":rare_count,"null_probability":rare_p,
                                         "p":expanded["overlap_at_least_five"]},
                "expanded_holm":expanded_holm},
            "numbers":family(f,list(UNIVERSE),0.1),
            "pairs":family(pair,list(combinations(UNIVERSE,2)),comb(6,2)/comb(60,2)),
            "note":"Holm e BY por família; BH exploratório sob dependência não verificada. Sensibilidade retrospectiva separada. Não rejeitar H0 não prova aleatoriedade."}
