"""Finite-pool covering designs, heuristic optimization and exact event counts."""
import hashlib
import itertools as it
import json
import math
import random
from collections import Counter
from .analysis import UNIVERSE, TOTAL

METHODS=("uniform","greedy","genetic","anneal","exact","milp","compare")
LEVELS=(2,3,4,5)

def validate_universe(numbers):
    nums=tuple(sorted(numbers))
    if not 6<=len(nums)<=60 or len(set(nums))!=len(nums) or any(n not in UNIVERSE for n in nums):
        raise ValueError("Universo: 6..60 dezenas distintas entre 1 e 60")
    return nums

def unrank(nums,rank,k=6):
    if not 0<=rank<math.comb(len(nums),k):
        raise ValueError("Rank inválido")
    result=[]; start=0
    for remaining in range(k,0,-1):
        for i in range(start,len(nums)-remaining+1):
            count=math.comb(len(nums)-i-1,remaining-1)
            if rank<count:
                result.append(nums[i]); start=i+1; break
            rank-=count
    return tuple(result)

def candidates(numbers,limit,seed):
    nums=validate_universe(numbers)
    if not 1<=limit<=5000: raise ValueError("Limite de candidatos: 1..5000")
    total=math.comb(len(nums),6)
    if total<=limit: return list(it.combinations(nums,6))
    rng=random.Random(seed)
    return [unrank(nums,r) for r in sorted(rng.sample(range(total),limit))]

class Problem:
    def __init__(self,pool,games,weights):
        if not 1<=games<=len(pool) or games>100:
            raise ValueError("Quantidade: 1..100 e não maior que conjunto candidato")
        if len(weights)!=4 or any(type(w)!=int or not 0<=w<=100 for w in weights) or not any(weights):
            raise ValueError("Quatro pesos inteiros 0..100; pelo menos um positivo")
        self.pool=pool; self.games=games; self.weights=tuple(weights)
        self.features=[frozenset((k,s) for k,w in zip(LEVELS,weights) if w for s in it.combinations(g,k)) for g in pool]
        self.ids=tuple(range(len(pool)))
    def score_features(self,features):
        return sum(self.weights[k-2] for k,_ in features)
    def score(self,ids):
        return self.score_features(set().union(*(self.features[i] for i in ids)))
    def greedy(self):
        ids=[]; covered=set(); remaining=set(self.ids)
        for _ in range(self.games):
            best=max(remaining,key=lambda i:(self.score_features(self.features[i]-covered),-i))
            remaining.remove(best); ids.append(best); covered.update(self.features[best])
        return tuple(sorted(ids))
    def uniform(self,rng):
        return tuple(sorted(rng.sample(self.ids,self.games)))
    def mutate(self,ids,rng):
        if self.games==len(self.pool): return ids
        picked=set(ids); drop=rng.choice(ids)
        add=rng.choice([i for i in self.ids if i not in picked])
        return tuple(sorted((picked-{drop})|{add}))
    def anneal(self,rng,iterations):
        current=self.greedy(); value=self.score(current); best=current; best_score=value
        temperature=max(1.,value/self.games)
        for i in range(iterations):
            trial=self.mutate(current,rng); score=self.score(trial)
            t=temperature*(0.01**(i/max(1,iterations-1)))
            if score>=value or rng.random()<math.exp((score-value)/t):
                current,value=trial,score
            if score>best_score: best,best_score=trial,score
        return best
    def genetic(self,rng,iterations,population=12):
        pop=[self.greedy()]+[self.uniform(rng) for _ in range(population-1)]
        for _ in range(iterations):
            ranked=sorted(pop,key=lambda x:(-self.score(x),x))
            elite=ranked[:max(2,population//3)]
            pop=list(elite)
            while len(pop)<population:
                a,b=rng.sample(elite,2)
                common=set(a)&set(b)
                available=sorted((set(a)|set(b))-common)
                child=tuple(sorted(common|set(rng.sample(available,self.games-len(common)))))
                pop.append(self.mutate(child,rng) if rng.random()<.8 else child)
        return min(pop,key=lambda x:(-self.score(x),x))
    def exact(self):
        count=math.comb(len(self.pool),self.games)
        if count>100000 or count*self.games>500000:
            raise ValueError("Busca exata excede limite; reduza candidatos/jogos ou use MILP")
        best=self.greedy(); value=self.score(best)
        for ids in it.combinations(self.ids,self.games):
            score=self.score(ids)
            if score>value: best,value=ids,score
        return best
    def milp(self,seconds):
        try:
            import numpy as np
            from scipy.optimize import milp, Bounds, LinearConstraint
            from scipy.sparse import coo_matrix
        except ImportError as exc:
            raise RuntimeError("MILP requer requirements-optimization.txt") from exc
        # x_i selects ticket; y_s means covered subset. y_s <= sum of containing x_i.
        labels=sorted(set().union(*self.features)); n=len(self.pool); m=len(labels)
        index={s:j for j,s in enumerate(labels)}
        rows=[0]*n; cols=list(range(n)); data=[1.]*n
        for i,features in enumerate(self.features):
            for s in features:
                rows.append(index[s]+1); cols.append(i); data.append(-1.)
        for j in range(m):
            rows.append(j+1); cols.append(n+j); data.append(1.)
        A=coo_matrix((data,(rows,cols)),shape=(m+1,n+m)).tocsc()
        objective=np.array([0.]*n+[-float(self.weights[k-2]) for k,_ in labels])
        lower=np.array([float(self.games)]+[-np.inf]*m)
        upper=np.array([float(self.games)]+[0.]*m)
        r=milp(objective,integrality=np.ones(n+m),bounds=Bounds(0,1),
               constraints=LinearConstraint(A,lower,upper),
               options={"time_limit":float(seconds),"mip_rel_gap":0.0})
        if r.x is None:
            raise RuntimeError(f"MILP sem solução viável: status {r.status}")
        ids=tuple(i for i in range(n) if r.x[i]>.5)
        if len(ids)!=self.games: raise RuntimeError("Solução MILP inválida")
        bound=getattr(r,"mip_dual_bound",None); gap=getattr(r,"mip_gap",None)
        return ids,{"status":int(r.status),"optimal":r.status==0,
                    "upper_bound":-float(bound) if bound is not None and math.isfinite(bound) else None,
                    "gap":float(gap) if gap is not None and math.isfinite(gap) else None}

def validate_games(games):
    games=[tuple(sorted(g)) for g in games]
    if not games or len(set(games))!=len(games) or any(len(g)!=6 or len(set(g))!=6 or any(n not in UNIVERSE for n in g) for g in games):
        raise ValueError("Jogos distintos de seis dezenas válidas")
    return games

def exact_events(games):
    """Union of full 60-number draws with >=4, >=5, or 6 hits."""
    games=validate_games(games)
    if len(games)>30: raise ValueError("Probabilidade exata: máximo 30 jogos por memória")
    any4=set(); any5=set(); any6=set()
    def mask(values): return sum(1<<(n-1) for n in values)
    for g in games:
        outside=sorted(set(UNIVERSE)-set(g))
        for k in (4,5,6):
            # Split each valid outcome uniquely by its intersection with this ticket.
            tails=[mask(c) for c in it.combinations(outside,6-k)]
            for s in it.combinations(g,k):
                head=mask(s)
                for tail in tails:
                    draw=head|tail; any4.add(draw)
                    if k>=5: any5.add(draw)
                    if k==6: any6.add(draw)
    return {k:{"outcomes":len(s),"probability":len(s)/TOTAL} for k,s in [(4,any4),(5,any5),(6,any6)]}

def metrics(games,numbers,weights):
    games=validate_games(games); nums=validate_universe(numbers)
    if any(not set(g)<=set(nums) for g in games): raise ValueError("Jogo fora do universo")
    counts={k:Counter(s for g in games for s in it.combinations(g,k)) for k in LEVELS}
    coverage={}
    for k,c in counts.items():
        total=math.comb(len(nums),k); upper=min(total,len(games)*math.comb(6,k))
        coverage[k]={"unique":len(c),"universe_subsets":total,"fraction":len(c)/total,
                     "upper_bound":upper,"redundancy":len(games)*math.comb(6,k)-len(c),
                     "full_cover":len(c)==total}
    intersections=[len(set(a)&set(b)) for a,b in it.combinations(games,2)]
    return {"coverage":coverage,"objective":sum(weights[k-2]*len(counts[k]) for k in LEVELS),
            "objective_upper_bound":sum(weights[k-2]*coverage[k]["upper_bound"] for k in LEVELS),
            "mean_hamming":sum(12-2*x for x in intersections)/len(intersections) if intersections else None,
            "min_hamming":12-2*max(intersections) if intersections else None,
            "mean_jaccard_distance":sum(1-x/(12-x) for x in intersections)/len(intersections) if intersections else None,
            "jackpot_probability":len(games)/TOTAL}

def optimize(numbers=UNIVERSE,games=10,limit=300,weights=(0,0,1,1),method="compare",
             iterations=100,seed=42,seconds=30,events=False):
    nums=validate_universe(numbers)
    if method not in METHODS or not 1<=iterations<=2000 or not 1<=seconds<=600:
        raise ValueError("Método, iterações ou tempo inválido")
    if events and games>30: raise ValueError("Probabilidade exata: máximo 30 jogos")
    pool=candidates(nums,limit,seed); p=Problem(pool,games,weights)
    methods=("uniform","greedy","genetic","anneal") if method=="compare" else (method,)
    results={}
    for name in methods:
        rng=random.Random(f"v04:{seed}:{name}")
        solver={}
        if name=="uniform": ids=p.uniform(rng)
        elif name=="greedy": ids=p.greedy()
        elif name=="genetic": ids=p.genetic(rng,iterations)
        elif name=="anneal": ids=p.anneal(rng,iterations)
        elif name=="exact":
            ids=p.exact(); solver={"optimal":True}
        else: ids,solver=p.milp(seconds)
        portfolio=[pool[i] for i in ids]
        result=metrics(portfolio,nums,weights)
        result.update(games=portfolio,solver=solver)
        if events: result["exact_at_least_hits"]=exact_events(portfolio)
        results[name]=result
    return {"version":"0.4","universe":nums,"candidate_count":len(pool),
            "candidate_universe_size":math.comb(len(nums),6),"complete_candidate_pool":len(pool)==math.comb(len(nums),6),
            "candidate_sha256":hashlib.sha256(json.dumps(pool,separators=(",",":")).encode()).hexdigest(),
            "games_per_method":games,"weights":dict(zip(LEVELS,weights)),"seed":seed,"iterations":iterations,
            "results":results,"notes":["Objectives count distinct subsets, not winning chances.",
                "Optimality is relative to the candidate pool; weighted objectives need not be Pareto-complete.",
                "Full cover of k-subsets implies at least k hits if at least k drawn numbers are in the selected universe.",
                "Uniform baseline uses the same candidate pool; no predictive superiority is implied."]}
