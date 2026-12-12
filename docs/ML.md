# Machine learning v0.6

This is a scientific comparison of marginal probability estimators, not a tool to predict a winning ticket. Under uniform independent draws, each number occurs with probability 0.1 and all 6-number combinations have equal probability. Model output is 60 marginal probabilities, not a joint distribution. Never multiply them to estimate a lottery ticket's chance. No betting or strategy recommendation is made.

## Models
Uniform reference, Beta(1,9) marginal posterior means from all prior draws, logistic regression, random forest, MLP, XGBoost, LSTM, GRU, small Transformer, equal-weight ensemble of Bayes/logistic/forest. Fixed hyperparameters; no tuning on test window. The Bayesian model is a marginal model, not a joint Bayesian model. Isolation Forest separately scores realized draws using sum, range, parity, consecutive pairs and bands; these are descriptive anomaly scores, not p-values or evidence of fraud.

Features are prior cumulative and moving frequencies, gap, previous occurrence, number and parity. Sequence models use last L draws represented by 60 binary indicators. All features at t are based only on draws before t. Rolling windows and sequences can use earlier draws outside the model fitting window; the Bayesian model uses expanding history. At each refit, target contests precede forecast contest. Models train on at most train-window past targets after lookback warmup. Standard scaling fits only training rows. All test contests have stored probabilities and fit boundaries. The logit shift enforces marginal sum six, but is not a calibrated joint law or evidence of calibration. Calibration bins report observed rate and mean probability.

Metrics: Brier score (mean squared binary error) and mean marginal binary log loss across 60 numbers. Uniform theoretical scores: 0.09 and -0.1 ln(0.1)-0.9 ln(0.9). Lower is better. Paired moving-block bootstrap intervals for differences vs uniform are pointwise/exploratory and do not correct for multiple models. Contest is the sampling unit; individual numbers in one draw are dependent. Freeze start/end, models and settings before evaluating; reserve a final untouched chronological segment and prospective observations. Training incorporates newly available observations according to refit schedule. No actual predictive advantage is established.

## Install
Core uniform/Bayes require no external packages.
    python3 -m venv .venv
    .venv/bin/python -m pip install -r requirements-ml.txt
Optional:
    .venv/bin/python -m pip install -r requirements-xgboost.txt
    .venv/bin/python -m pip install -r requirements-deep.txt

CPU remains the default. The `--device cpu|cuda|auto` option supports explicit GPU training for XGBoost and the deep models, not the classical scikit-learn estimators. Use an isolated CUDA-enabled environment (the CPU requirements file is not a CUDA installer). Verify `torch.cuda.is_available()`, XGBoost device support, and actual device metadata; explicit CUDA must not silently fall back. The physical MyHoneyBee validation is documented in the December campaign. Before CUDA runs set `CUBLAS_WORKSPACE_CONFIG=:4096:8`; preserve package versions, driver, device and seeds. Determinism is not a cross-device bitwise guarantee. Results depend on versions and hardware; record pip freeze and Git commit. JSON reports persist forecasts and protocol, not serialized trained weights. No untrusted pickle loading. Use a compute node for large experiments.

## Commands
    MEGASENA_TEST_CUDA=1 python -m unittest discover -s tests -p test_ml.py -v
    python -m megasena ml --start 101 --end 150 --models uniform xgboost lstm gru transformer --device cuda --epochs 5

Run the CUDA examples only in the validated GPU environment.
    python3 -m megasena ml --start 101 --end 150 --models uniform bayes --block 10
    .venv/bin/python -m megasena ml --start 101 --end 150 --models uniform bayes logistic forest mlp ensemble
    .venv/bin/python -m megasena ml --start 101 --end 150 --models uniform xgboost lstm gru transformer --epochs 5
    .venv/bin/python -m megasena anomaly --start 101 --end 150

Adjust to actual complete history. Use Slurm: START=101 END=150 sbatch hpc/ml.slurm. No server service changes.
