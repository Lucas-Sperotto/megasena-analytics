"""Exact probabilities, descriptive statistics and experimental portfolios."""
from collections import Counter
from itertools import combinations
from math import comb
import random
import hashlib
import statistics
from concurrent.futures import ProcessPoolExecutor

UNIVERSE = tuple(range(1,61))
TOTAL = comb(60,6)
STRATEGIES = ("uniform","frequency","recent","overdue","balanced","diverse")

def probability(k):
    if not 0 <= k <= 6:
        raise ValueError("k deve estar em 0..6")
    return comb(6,k)*comb(54,6-k)/TOTAL

def describe(draws):
    draws = list(draws)
    if not draws:
        raise ValueError("Sem sorteios")
    n = len(draws)
    freq = Counter(x for d in draws for x in d)
    last = {x: i for i,d in enumerate(draws) for x in d}
    pairs = Counter(p for d in draws for p in combinations(sorted(d),2))
    triples = Counter(p for d in draws for p in combinations(sorted(d),3))
    sums = [sum(d) for d in draws]
    overlaps = Counter(len(set(a)&set(b)) for a,b in zip(draws,draws[1:]))
    return {"draws": n, "expected_per_number": n/10,
            "frequencies": {x:freq[x] for x in UNIVERSE},
            "overdue": {x:n-1-last.get(x,-1) for x in UNIVERSE},
            "never_seen": [x for x in UNIVERSE if x not in last],
            "sum_mean": statistics.mean(sums), "sum_variance": statistics.pvariance(sums),
            "sum_histogram": dict(Counter(sums)),
            "even_histogram": dict(Counter(sum(x%2==0 for x in d) for d in draws)),
            "consecutive_histogram": dict(Counter(sum(b-a==1 for a,b in zip(sorted(d),sorted(d)[1:])) for d in draws)),
            "previous_overlap": dict(overlaps),
            "top_pairs": pairs.most_common(30), "top_triples": triples.most_common(30),
            "exact_hit_probabilities": {k:probability(k) for k in range(7)}}

def statistic(draws):
    draws = list(draws)
    expected = len(draws)/10
    counts = Counter(x for d in draws for x in d)
    return sum((counts[x]-expected)**2/expected for x in UNIVERSE)

def audit(draws, reps=199, seed=42):
    if reps < 1 or not draws:
        raise ValueError("Amostra e réplicas positivas")
    rng = random.Random(seed)
    observed = statistic(draws)
    exceed = sum(statistic([rng.sample(UNIVERSE,6) for _ in draws]) >= observed for _ in range(reps))
    return {"statistic":observed,"p_monte_carlo":(exceed+1)/(reps+1),"replicates":reps,"seed":seed,
            "null":"uniform independent draws without replacement"}

def weighted_sample(rng, weights):
    pool = list(UNIVERSE)
    w = list(weights)
    chosen = []
    for _ in range(6):
        idx = rng.choices(range(len(pool)),weights=w,k=1)[0]
        chosen.append(pool.pop(idx))
        w.pop(idx)
    return tuple(sorted(chosen))

def generate(history, games, strategy, rng):
    if not 1 <= games <= 1000 or strategy not in STRATEGIES:
        raise ValueError("1..1000 jogos; estratégia válida")
    history = list(history)
    freq = Counter(x for d in (history[-100:] if strategy=="recent" else history) for x in d)
    last = {x:i for i,d in enumerate(history) for x in d}
    weights = [1+freq[x] if strategy!="overdue" else 1+len(history)-1-last.get(x,-1) for x in UNIVERSE]
    selected = set()
    result = []
    covered = set()
    for _ in range(games):
        candidates = set()
        while len(candidates) < (24 if strategy=="diverse" else 1):
            if strategy in ("frequency","recent","overdue"):
                game = weighted_sample(rng,weights)
            elif strategy == "balanced":
                game = tuple(sorted(rng.sample(UNIVERSE[::2],3)+rng.sample(UNIVERSE[1::2],3)))
            else:
                game = tuple(sorted(rng.sample(UNIVERSE,6)))
            if game not in selected:
                candidates.add(game)
        game = max(sorted(candidates),key=lambda g: sum(p not in covered for p in combinations(g,4))) if strategy=="diverse" else next(iter(candidates))
        selected.add(game)
        covered.update(combinations(game,4))
        result.append(game)
    return result

def coverage(games):
    return {k:len({p for g in games for p in combinations(g,k)}) for k in (2,3,4,5,6)}

def backtest(rows,start,games,seed,strategies=STRATEGIES):
    if not 2 <= start <= len(rows):
        raise ValueError("start deve selecionar concurso após treinamento")
    history = [r[2] for r in rows]
    result = {}
    for strategy in strategies:
        rng = random.Random(seed)
        counts = Counter()
        contests_with_prize = 0
        for i in range(start-1,len(history)):
            portfolio = generate(history[:i],games,strategy,rng)
            drawn = set(history[i])
            hits = [len(drawn.intersection(g)) for g in portfolio]
            counts.update(hits)
            contests_with_prize += max(hits)>=4
        result[strategy] = {"hits":{k:counts[k] for k in range(7)},
                            "contests_with_at_least_one_4plus":contests_with_prize,
                            "tickets":sum(counts.values())}
    return {"start":start,"end":len(rows),"seed":seed,"games_per_contest":games,"strategies":result,
            "note":"Exploratório; resultados não constituem evidência prospectiva."}

def _simulate_chunk(args):
    trials,seed = args
    rng = random.Random(seed)
    ticket = set(range(1,7))
    counts = Counter(len(ticket.intersection(rng.sample(UNIVERSE,6))) for _ in range(trials))
    return dict(counts)

def chunk_seed(seed,index):
    """Domain-separated deterministic seed; no adjacent-seed chunk reuse."""
    return int.from_bytes(hashlib.sha256(f"megasena-sim-v2:{seed}:{index}".encode()).digest(),"big")

def simulate(trials,workers,seed):
    if not 1 <= workers <= 64 or trials < 1:
        raise ValueError("trials >= 1, workers 1..64")
    # Fixed chunk size and independent deterministic seeds; independent of workers.
    chunks = [(min(10000,trials-i),chunk_seed(seed,i//10000)) for i in range(0,trials,10000)]
    counts = Counter()
    if workers == 1:
        for c in map(_simulate_chunk,chunks): counts.update(c)
    else:
        with ProcessPoolExecutor(max_workers=workers) as pool:
            for c in pool.map(_simulate_chunk,chunks): counts.update(c)
    return {"trials":trials,"seed":seed,"workers":workers,"hits":{k:counts[k] for k in range(7)},
            "exact_probabilities":{k:probability(k) for k in range(7)},"rng_protocol":"sha256-chunks-v2"}
