# Evaluation protocol v0.3

Choose start/end, strategies, seeds and bootstrap settings before examining evaluation results. Initial training contains contests 1..start-1; each portfolio uses only earlier draws. The end is required. Reserve a final chronological segment for one-time confirmation; no tuning on it. The command supports fixed windows but does not enforce preregistration. For prospective evaluation publish settings and commit before future draws.

All strategies use equal numbers of distinct experimental tickets. Seeds are deterministic per contest. The data prefix is hashed (SHA-256); uniform is the mandatory baseline. No actual bets are placed.

Metrics: mean hits, fraction of contests with any >=4 hits averaged over seeds, fraction of winning tickets, hit histogram. Under independent uniform draws, expected mean hits is 0.6; expected winning-ticket fraction is the sum of hypergeometric probabilities for 4,5,6. For m distinct tickets jackpot probability is m/C(60,6); lower-tier portfolio probabilities depend on overlap.

Circular moving-block percentile bootstrap over contest-level seed averages and paired differences versus uniform. Exploratory pointwise 95% intervals, not multiplicity-adjusted. Stationarity and block length matter. Degenerate intervals cannot exclude rare unobserved events. Seeds share draw history and are not independent historical samples. No automatic strategy recommendations.

## Economics
Optional CSV header:

    contest,cost,prize4,prize5,prize6

Use documented historical simple-ticket costs and individual payouts in BRL, decimal point, no thousands separators. Every evaluation contest must have a row. No imputation: zero is allowed only if explicitly intended. Preserve source references externally. Values parsed as integer cents. Financial totals sum virtual runs, not real spending. ROI=(gross-cost)/cost. Payouts conditional on historical values, not counterfactual: additional winners would change shares. No inflation/tax adjustment. Fixed-payout scenario computes expectation, loss probability and standard deviation for one ticket; not a future forecast.

## Stargate
    python3 -m megasena evaluate --start 101 --end 200 --games 10 --seeds 42 43 44 --bootstrap-reps 399 --block 10

Adjust interval to a preregistered window within downloaded history. For longer runs use a compute node or hpc/evaluate.slurm. Optional --finance PATH. No paid API.
