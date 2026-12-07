# Combinatorial optimization / Otimização combinatória

Universe U: 6..60 distinct numbers. Candidate set P: all 6-subsets if small, otherwise uniform sample of ranks without replacement. Its size is capped at 5000. Portfolio S selects exactly m distinct candidates, m <= 100. Coverage C_k(S) is the union of all k-subsets of selected tickets. Objective F(S)=sum_{k=2..5} w_k |C_k(S)| for nonnegative integer weights, at least one positive. This is weighted maximum coverage; varying weights explores trade-offs, not necessarily the entire Pareto frontier. Metrics include redundancy, Hamming distance of binary incidence vectors and Jaccard distance.

Methods: uniform random sample from the identical finite candidate pool, greedy marginal gain, genetic algorithm with elitism and swap mutation, simulated annealing initialized with greedy, bounded exhaustive enumeration, optional SciPy/HiGHS MILP. Fixed seeds and lexicographic rank sampling allow reproduction. MILP may terminate at a time limit; report solver status, gap and dual bound, never label it optimal unless solver reports success. Exhaustive search proves optimum only within candidate pool, with an explicit search-size cap. A sampled pool is not the complete lottery universe. The elementary upper bound per k is min(C(|U|,k), m*C(6,k)); equality is not always feasible.

MILP uses binary x_i and y_s:
- sum_i x_i = m
- y_s <= sum_{i:s subset ticket_i} x_i
- maximize sum_s w_{|s|} y_s.
Only features with positive weights are modeled. The coverage objective is recomputed from the returned portfolio.

A full k-cover guarantees at least k matches conditional on at least k of the drawn numbers belonging to U. Partial coverage is not a guarantee. Coverage fraction is not the probability of winning a lower prize. The exact-probabilities flag enumerates the union of 60-number draw outcomes having at least 4, at least 5, or 6 matches to any ticket, using integer bit masks to avoid double-counting. The three events are nested; at least four includes five and six. Divide the count by C(60,6). Cap: 30 tickets per portfolio; memory grows with union size. Jackpot chance is always m/C(60,6) for distinct tickets. Exact probabilities assume uniform draws and do not imply positive return.

## Experiments
    python3 -m megasena optimize --numbers 1 2 3 4 5 6 7 8 9 10 11 12 --games 10 --candidates 300 --weights 1 2 1 1 --method compare --iterations 100 --seed 42
    python3 -m megasena optimize --numbers 1 2 3 4 5 6 7 8 --games 3 --candidates 28 --method exact --weights 0 0 1 1

Repeat multiple seeds and report candidate pool, weights, computation budgets and objective/coverage, not only the best run. No historical selection or prospective evaluation in this module; v0.3 evaluates the original strategies, not these new methods. CLI compare includes uniform, greedy, genetic and anneal; exact and MILP run separately. The exact event counter may use substantial memory; use compute nodes for larger comparisons.
