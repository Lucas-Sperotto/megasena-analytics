# Mega-Sena Analytics

Laboratório científico aberto de estatística, probabilidade e computação de alto desempenho. GPL-3.0. Não realiza apostas, não promete ganhos e não possui vínculo com a CAIXA. Sob sorteios uniformes independentes, todas as combinações simples têm a mesma chance (1/50.063.860).

## Executar no Linux / Stargate

Python 3.10+; sem bibliotecas externas. Na raiz:

    python3 -m unittest discover -s tests -v
    python3 -m megasena sync
    python3 -m megasena report
    python3 -m megasena backtest --start 101 --games 10 --seed 42
    python3 -m megasena simulate --trials 100000 --workers 2 --seed 42
    python3 -m megasena generate --games 10 --strategy diverse --seed 42
    python3 -m megasena serve

Painel local: http://127.0.0.1:8766 (via túnel SSH). Arquivos locais em data/; não versionados. Para detalhes de implantação, consulte [Stargate](docs/STARGATE.md); para limites científicos, [Metodologia](docs/METHODOLOGY.md).

A primeira sincronização percorre todos os concursos individualmente, respeitando intervalo e retomada. Pode demorar; não execute múltiplos coletores simultaneamente. Se a API oficial estiver indisponível, não inventamos resultados. O comando report exige uma base contínua desde o concurso 1.

## Status

v1.0.0rc1: coleta incremental, SQLite com payload bruto e hash, análise descritiva, teste global de uniformidade por simulação, probabilidades exatas, geração de combinações experimentais, cobertura, backtesting temporal, Monte Carlo multiprocessado, painel local e testes. Inclui importação XLSX, exportação CSV/Parquet, revisões de payload e inferência com testes globais e correção de multiplicidade. Inclui também otimização combinatória, backends HPC e avaliação de modelos de aprendizado de máquina. Inclui dashboard científico local. Inclui orquestração de experimentos e snapshots. Candidata operacional: instalação, backup, restauração, saúde e serviços locais. Aceite pendente. Nenhum resultado histórico foi pré-carregado nem nenhuma superioridade demonstrada.

English: reproducible statistical laboratory for Brazilian Mega-Sena draws. The uniform null model is the baseline; historical patterns are not forecasts. See the methodology for limitations.

## Novidades v0.2
Para carga consolidada, crie um ambiente virtual opcional:

    python3 -m venv .venv
    .venv/bin/python -m pip install -r requirements-bulk.txt
    .venv/bin/python -m megasena bulk
    .venv/bin/python -m megasena sync
    python3 -m megasena infer --reps 999 --seed 42
    python3 -m megasena export reports/draws.csv

Para importar um XLSX previamente baixado no portal oficial, use bulk --file CAMINHO. Para Parquet, instale requirements-parquet.txt no ambiente virtual e execute export reports/draws.parquet com seu Python. O endpoint e o formato real do arquivo precisam de verificação operacional; a API incremental continua disponível como fallback. Não há necessidade de instalar dependências para as demais funcionalidades.

## Novidades v0.3
    python3 -m megasena evaluate --start 101 --end 200 --games 10 --seeds 42 43 44 --block 10
    python3 -m megasena scenario --cost 6 --prize4 1000 --prize5 50000 --prize6 10000000

Scenario values are illustrative, not official prices/prizes. See [evaluation protocol](docs/EVALUATION.md) for frozen windows, optional finance CSV, paired bootstrap and limitations. On Slurm: START=101 END=200 sbatch hpc/evaluate.slurm. This module is sequential; Slurm requests one CPU. No predictive advantage established.

## Novidades v0.4

    python3 -m megasena optimize --games 10 --candidates 300 --method compare --exact-probabilities
    python3 -m megasena optimize --numbers 1 2 3 4 5 6 7 8 --games 3 --candidates 28 --method exact

Optional MILP solver:

    python3 -m venv .venv
    .venv/bin/python -m pip install -r requirements-optimization.txt
    .venv/bin/python -m megasena optimize --games 5 --candidates 60 --method milp --seconds 30

See [combinatorial optimization](docs/OPTIMIZATION.md). The objective counts unique subsets, not prediction accuracy. Exact outcome union can consume memory; limited to 30 games. All portfolios are virtual experiments. No historical database required.

## Novidades v0.5

    make -C hpc cpu
    python3 -m megasena hpc --backends python c cpp openmp --trials 100000 --workers 2 --repeats 3
    python3 -m megasena hpc --backends c openmp --mode enumerate --workers 2 --repeats 1

Optional MPI and CUDA:
    
    make -C hpc mpi
    make -C hpc cuda

See [HPC guide](docs/HPC.md). The new native module simulates and enumerates hits of one fixed experimental combination; it does not parallelize the whole historical/optimization pipeline. CUDA hardware validation requires a compatible GPU. No predictive advantage or Stargate benchmark claimed.

## Novidades v0.6

    python3 -m megasena ml --start 101 --end 150 --models uniform bayes
    .venv/bin/python -m pip install -r requirements-ml.txt
    .venv/bin/python -m megasena ml --start 101 --end 150 --models uniform bayes logistic forest mlp ensemble
    .venv/bin/python -m megasena anomaly --start 101 --end 150

Optional XGBoost and PyTorch CPU: requirements-xgboost.txt and requirements-deep.txt. See [ML protocol](docs/ML.md). Marginal probabilities only, no joint draw distribution or predictive advantage claimed. Frozen historical window and chronological training. JSON forecasts, no serialized weights in this milestone. Use compute nodes for larger runs.

## Novidades v0.7

    python3 -m megasena serve --port 8766 --reports reports

Open http://127.0.0.1:8766 (on the server or through an authorized SSH tunnel). Responsive read-only dashboard with light/dark/system theme, history, frequency map, cooccurrence/phi matrices, scientific report views and CSV/JSON downloads. Reports must be created by the CLI; the browser never runs experiments. No new dependencies. See [Dashboard](docs/DASHBOARD.md).

## Novidades v0.8

    python3 -m megasena pipeline --id baseline-01 --config config/pipeline.json
    python3 -m megasena pipeline --id baseline-01 --resume
    python3 -m megasena compare-runs baseline-01 baseline-02

Pipeline local, etapas limitadas, snapshot SQLite, manifesto com parâmetros e hashes, retomada por etapa e relatórios publicados atomicamente. Opcional: scripts de coleta diária, Slurm e systemd de usuário. Veja [Automação](docs/AUTOMATION.md). Não habilita tarefas automaticamente.

## Novidades v0.9 — auditoria e aceite

    bash scripts/acceptance.sh
    python3 -m megasena audit-db

The acceptance runner uses a temporary synthetic history and records evidence locally; the second command reads the actual database without modification. Optional dependency checks, full native enumeration, real-source verification and Stargate deployment must be documented separately. See [audit and release gates](docs/AUDIT.md). No production deployment is authorized by this milestone.

## v1.0.0rc1 — instalação e operação

    bash scripts/install.sh core
    .venv/bin/python -m megasena.ops preflight
    .venv/bin/python -m megasena sync
    .venv/bin/python -m megasena audit-db
    .venv/bin/python -m megasena pipeline --id baseline-01
    .venv/bin/python -m megasena serve

Profiles: core (no extra packages), science (XLSX, MILP, classical ML), full (adds XGBoost, Parquet and CPU PyTorch). Optional native builds require system compilers installed by the administrator. No sudo, service activation, public binding or real bets. See [user guide](docs/USER.md), [administrator guide](docs/ADMIN.md), [release checklist](docs/RELEASE.md) and [audit](docs/AUDIT.md).

This is a release candidate, not a validated production release. Previous main remains v0.5 until cumulative acceptance and integration. No actual Stargate deployment or official API verification has been performed.
