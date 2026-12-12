# Resultados dos testes executados — auditoria de 12/12/2026

**Commit:** `4e289da2eba1d89166ec8928865dbeffe18d8436`. Tudo foi executado em clone isolado (`git clone --no-hardlinks`) e numa base SQLite reconstruída fora do repositório. Nenhum serviço, branch ou dado do projeto foi alterado.

## 1. Ambiente

| Item | Valor |
| --- | --- |
| Sistema | Linux x86-64 (sandbox), 2 vCPUs, 7 GiB de RAM, sem GPU |
| Python | 3.13.18 |
| Compiladores | gcc 13.3.0 (via `cc`), g++ 13.3.0, clang-tidy |
| Bibliotecas | numpy 2.5.3, scipy 1.18.1, scikit-learn 1.9.1, openpyxl 3.1.5, defusedxml 0.7.1, joblib 1.6.0, threadpoolctl 3.7.0 |
| Ausentes | PyTorch, XGBoost, PyArrow, MPI, CUDA (a instalação de pacotes estava bloqueada) |
| Variáveis | `OMP_NUM_THREADS=1`, `OPENBLAS_NUM_THREADS=1` e `MKL_NUM_THREADS=1` nas execuções Python |

## 2. Suíte automatizada do projeto

Comando: `python3 -m unittest discover -s tests -v`. Resultado: **79 testes em 11,8 s; OK (7 pulados).**

| Módulo de teste | Testes | Pulados |
| --- | --- | --- |
| test_acceptance | 4 | 0 |
| test_audit_regressions | 10 | 1 (Parquet) |
| test_dashboard | 8 | 0 |
| test_evaluation | 8 | 0 |
| test_hpc | 7 | 3 (CUDA; MPI; nativos ainda não compilados nesta rodada) |
| test_lab | 7 | 0 |
| test_ml | 11 | 3 (PyTorch; CUDA; XGBoost) |
| test_ops | 4 | 0 |
| test_optimization | 11 | 0 |
| test_pipeline | 4 | 0 |
| test_v2 | 5 | 0 |

**Nativos:** `make -C hpc cpu` com `CFLAGS='-O3 -std=c11 -Wall -Wextra -Werror -Wconversion -Wshadow -Wpedantic'` e `CXXFLAGS='-O3 -std=c++17 -Wall -Wextra -Werror -Wshadow -Wpedantic'` compilou sem avisos. Em seguida, `python3 -m unittest discover -s tests -p test_hpc.py -v` rodou 7 testes, OK, 2 pulados (CUDA e MPI). `test_native_cpu` aprovado, com histogramas iguais entre Python, C, C++ e OpenMP com 3 workers.

**Cobertura de linhas** (`python -m trace --count`, só em processo; a CLI executada por subprocesso não é contada):

| Módulo | Linhas executáveis | Cobertura |
| --- | --- | --- |
| acceptance | 28 | 100% |
| analysis | 125 | 95% |
| bulk | 117 | 86% |
| campaigns | 154 | 96% |
| dashboard | 176 | 93% |
| data | 112 | 88% |
| evaluation | 141 | 94% |
| hpc | 131 | 90% |
| inference | 72 | 95% |
| ml | 214 | 81% |
| ops | 145 | 80% |
| optimization | 188 | 96% |
| pipeline | 215 | 94% |
| web | 90 | 91% |

`ml_deep.py` não foi coberto (PyTorch ausente).

## 3. Análise estática

| Ferramenta | Configuração | Resultado |
| --- | --- | --- |
| ruff 0.16.9 | do projeto (E9, F63, F7, F82) | sem achados |
| ruff 0.16.9 | `--select F,B,S,UP,SIM,PLR0912,PLR0915,PLW,E711,E712,E721,E722,E731,E741` | 56 achados: 17 B905 (`zip` sem `strict`), 9 S311 (RNG não criptográfico, esperado), 10 F401, 1 F841, 4 E721 (comparação `type(x)!=int` intencional para excluir `bool`), complexidade (PLR0912 e PLR0915 em main, do_GET, view, pipeline, evaluate_ml e evaluate), S603/S607/S310 (falsos positivos: subprocesso sem shell, URLs fixas) |
| mypy 2.3.1 | `--ignore-missing-imports` | sem saída (código não anotado, nada verificado de fato) |
| clang-tidy | analyzer, bugprone e cert | só o aviso de identificador reservado `_POSIX_C_SOURCE` (inócuo); mpi.c não analisado (sem `mpi.h`) |
| `bash -n` | scripts | sem erro de sintaxe (também verificado pela CI do projeto) |
| Links Markdown | 42 links relativos | 0 quebrados |
| Varredura de segredos | histórico Git inteiro, todos os refs | nenhum segredo; só texto da GPL |

## 4. Análise dinâmica do código nativo

| Teste | Resultado |
| --- | --- |
| ASan e UBSan (`-fsanitize=address,undefined -fno-sanitize-recover=all`) | limpo em simulação (200k), enumeração (300k) e seed 2⁶⁴−1 |
| Entradas inválidas (`simulate 0`, `simulate 10¹²+1`, `enumerate C(60,6)+1`, seed −1, seed 2⁶⁴, modo inválido, `1e3`, sem argumentos) | 8 de 8 terminam com código 2 |
| ThreadSanitizer (OpenMP, 2 threads) | 2 avisos em cpu.c:26 (redução em `critical`), falso positivo da libgomp não instrumentada |
| `-fopt-info-loop-optimized` | relatórios de otimização diferentes entre o serial e o OpenMP (base de AUD-12) |

## 5. Reproduções científicas

| Item | Comando ou método | Publicado | Obtido | Situação |
| --- | --- | --- | --- | --- |
| Digest da base | fonte terceira normalizada | d963a69d…163a | d963a69d…163a | idêntico |
| `audit-db` | base reconstruída | — | integridade ok, 3.097 revisões | ok |
| Inferência | `infer --reps 49999 --seed 42` (443 s) | 84,9615757184372; p 0,00344; Holm 0,01032 | idênticos (os três testes) | idêntico |
| Testes por dezena e pares | mesma execução | CSV | diferença < 10⁻¹³ | idêntico |
| Backtest multissemente | `evaluate --start 2 --end 3097 --games 5 --seeds 42..46 --bootstrap-reps 4999 --block 10` (108 s) | evaluation.csv | médias, histogramas, diferenças e IC bit a bit | idêntico |
| Backtest com semente única | `backtest --start 2 --games 5 --seed 42` (11 s) | 9, 9, 5, 4, 17, 5 | 9, 9, 5, 4, 17, 5 | idêntico |
| ML (6 modelos) | `ml … --models uniform bayes logistic forest mlp ensemble` (119 s) | ml.csv e calibration.csv | bit a bit | idêntico |
| Otimização U8, U12 e U60 | `optimize … --method compare --iterations 500 --seed 42 --exact-probabilities` | optimization.csv | idênticos | idêntico |
| Enumeração exata | `hpc/bin/{c,cpp,openmp} enumerate 50063860 42` | histograms.csv | idêntico | idêntico |
| 100M nativo | `hpc/bin/{c,openmp} simulate 100000000 42` | histograms.csv | idêntico | idêntico |
| Python `simulate` 1M | `simulate(1000000,2,42)` | histograms.csv | idêntico | idêntico |
| Carteira de 6 jogos | força bruta em C (50.063.860 sorteios) | 130.740 / 1.950 / 6 | idêntico | idêntico |
| Frequências, padrões, recortes temporais e somas | implementação independente | CSV e README | idênticos | idêntico |
| Monte Carlo independente | C, xoshiro256**, 10⁶ réplicas | p 0,00344 / 0,1035 / 0,05816 | 0,00332 / 0,1033 / 0,0571 | compatível (dentro do erro de Monte Carlo) |
| Isolation Forest (top 5) | `anomaly --start 21 --end 3097 --train-window 500 --seed 42` (102 s) | anomalies_top5.csv | idêntico (3.077 escores) | idêntico |

### 5.1 Isolation Forest

Reproduzido com scikit-learn 1.9.1 (a campanha usou 1.10.0): 3.077 escores. Os cinco maiores são 2900 (0,705243285133375), 1300 (0,6875953125645557), 2052 (0,6621928735026026), 2508 (0,6578539522970259) e 25 (0,6484103713923806), idênticos a `anomalies_top5.csv` até a última casa. Os escores são descritivos e calculados após observar cada concurso; não são valores-p.

## 6. Aderência dos geradores à distribuição exata

| Amostra | χ² | gl | p |
| --- | --- | --- | --- |
| 100M nativo, seed 42 | 5,26 | 6 | 0,51 |
| Python 1M, seed 42 (5 e 6 agrupados) | 4,65 | 5 | 0,46 |

## 7. Dashboard: testes dinâmicos (porta local isolada)

- **Rotas funcionais (17), todas 200:** `/`, `/history`, `/history?number=10&page=2`, `/statistics`, `/matrix?mode=phi`, `/reports`, `/report?name=infer.json`, `/export/report.json?name=infer.json`, `/export/draws.csv`, `/campaigns`, `/campaigns?section=ml&sort=log_loss&model=gru`, `/campaigns?section=portfolio`, `/campaigns?section=reproducibility`, `/campaign/figure`, `/campaign/data`, `/campaign/manifest` e `/healthz`.
- **Ataques e entradas inválidas (18), todos bloqueados:** traversal simples e codificado, symlink para `/etc/passwd`, traversal em `campaign` e `name`, injeção CRLF em dois cabeçalhos, XSS em `number`, `section`, `model` e no caminho, `number=61`, `page=999999999`, campanha inexistente, 13 parâmetros, URL com mais de 2048 caracteres, `//evil.example/x` e `javascript:alert(1)`. Resultados: 404, 400 ou 414, sem reflexo bruto e sem cabeçalho injetado.
- **Host:** `attacker.example` e `127.0.0.1.nip.io` → 403; `localhost:1` → 200.
- **Métodos:** POST → 405; HEAD e OPTIONS → 501.
- **Latência:** cerca de 60 ms em `/`, `/statistics` e `/matrix?mode=phi`; 1,8 ms em `/campaigns?section=ml`.
- **Bloqueio:** com uma conexão incompleta aberta, `/healthz` respondeu em 10,01 s.

## 8. Reprodução de defeito histórico

`git archive origin/feat/scientific-lab-v1.0` seguido de `python3 -m megasena --db BASE generate --games 3 --strategy uniform --seed 42` termina com `UnboundLocalError: cannot access local variable 'TOTAL'`. Na main atual, o mesmo comando funciona. Isso confirma a correção da PR #14 e o defeito em `docs/ADMIN.md:6` (AUD-04).

## 9. Testes não executados

PyTorch (LSTM, GRU, Transformer), XGBoost, PyArrow (Parquet), MPI (`test_mpi`), CUDA (`test_cuda`, `test_ml_cuda`), workflow CUDA, unidades systemd, Slurm, API e XLSX reais da CAIXA, `scripts/install.sh` (exige rede para pip), `scripts/daily.sh` (exige API) e `verify-experiment-evidence.py` (ZIPs ausentes).
