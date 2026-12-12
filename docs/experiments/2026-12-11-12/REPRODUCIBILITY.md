# Proveniência, execução e reprodução

Use a revisão correspondente à execução, checkout separado e banco congelado **somente leitura**. Não execute sync sobre o snapshot, não substitua a base de produção. SHA-256 do SQLite e digest normalizado: [manifesto](evidence-manifest.json). A cópia do backup verificada no PC tem 3097 concursos e 3097 revisões, zero payloads sem revisão. Backups SQLite não estão nos ZIPs de resultados; preservar separadamente.

## Ambiente
| Recurso | Stargate master | MyHoneyBee |
|---|---|---|
| CPU | 2× Xeon 5160, 4 CPUs lógicas, sem AVX/SSE4 | i7-12650H, 16 CPUs lógicas expostas WSL |
| SO | Ubuntu 26.04.1, Linux 7.0.0-44 | Ubuntu 24.04.5, WSL2 Linux 6.18.33.2 |
| Python | 3.14.4 stdlib, data/venv-core | 3.12.3, .venv-cuda |
| Memória sistema | 3,3 GiB | 7,6 GiB |
| GPU | não disponível | RTX 4050 Laptop, 6 GiB, SM 8.9 |
| CUDA | indisponível | driver Windows 581.57, toolkit 13.0.88 |
| GCC | 15.2.0 (Python build) | 13.3.0 |
| Bibliotecas | core | numpy 2.5.5, scipy 1.18.1, sklearn 1.10.0, xgboost 3.4.1, torch 2.9.1+cu130, openpyxl 3.1.5, pyarrow 23.0.1 |

O NumPy científico no Xeon apresentou SIGILL; causa exata não confirmada. Não reinstalar driver Linux no WSL. Instalar dependências conforme README e fixar versões a partir de packages.txt nos ZIPs. Teste matricial 2048×2048 CUDA 0,14324 s, valores finitos, não benchmark controlado. O script de instalação PR14 preserva ambientes separados e detecta import incompatível; PR15 adiciona --device cpu|cuda|auto. CPU padrão.

## Cronologia (UTC)
| Etapa | Início | Fim |
|---|---|---|
| Stargate inicial/snapshot | 11/12 12:57:46 | 12:57:51 |
| Estatística | 12:57:51 | 13:00:24 |
| Inferência | 13:00:24 | 13:19:29 |
| Backtest | 13:19:29 | 13:19:59 |
| Avaliação | 13:19:59 | 13:24:42 |
| Otimizações | 13:24:42 | 13:24:46 |
| ML core | 13:24:46 | 13:25:09 |
| Monte Carlo | 13:25:09 | 13:25:12 |
| 6 generate falhas | 13:25:12 | 13:25:15 |
| HPC 1M | 13:25:15 | 13:25:46 |
| HPC 100M | 13:25:46 | 13:27:58 |
| HPC enumeração | 13:27:58 | 13:29:39 |
| ZIP | 13:29:39 | 13:29:40 |
| PR14 aceite | 11/12 17:08:46 | log final sem timestamp preciso |
| PC início | 12/12 12:33:08 | 12:33:27 |
| ML misto | 12:33:27 | 12:37:29 |
| ML CPU | 12:37:29 | 12:38:43 |
| Anomalias | 12:38:43 | 12:40:14 |
| MILP completo | 12:40:14 | 12:40:17 |
| MILP reduzido | 12:40:17 | 12:45:17 |
| HPC 1M | 12:45:17 | 12:45:29 |
| HPC 100M | 12:45:29 | 12:46:03 |
| HPC enumeração | 12:46:03 | 12:46:52 |
| OpenMP 1/2/4/8/16 | 12:46:52 | 12:48:36 |
| ZIP | 12:48:36 | 12:48:38 |

## Comandos equivalentes (não executar contra produção)
Ative o Python da máquina, defina DB para caminho absoluto do snapshot e OUT para diretório novo; as linhas abaixo reconstituem parâmetros das rodadas. Seed 42 salvo quando não há parâmetro explícito. Use `set -euo pipefail` em script bash; preserve stderr, status e hashes; execute com nohup se necessário, sem tmux. Não confundir tempos do script com mediana HPC.

```bash
# Stargate, revisão 7969db0
python -m megasena.ops verify-backup "$(dirname "$DB")"
python -m megasena --db "$DB" audit-db
python -m megasena --db "$DB" export "$OUT/draws.csv"
m() { python -m megasena --db "$DB" "$@"; }
m report --audit-reps 9999 --seed 42
m infer --reps 49999 --seed 42
m backtest --start 2 --games 5 --seed 42
m evaluate --start 2 --end 3097 --games 5 --seeds 42 43 44 45 46 --bootstrap-reps 4999 --block 10
m optimize --games 10 --candidates 300 --weights 1 2 1 1 --method compare --iterations 500 --seed 42 --exact-probabilities
m optimize --numbers $(seq 1 12) --games 10 --candidates 300 --weights 1 2 1 1 --method compare --iterations 500 --seed 42 --exact-probabilities
m optimize --numbers $(seq 1 8) --games 3 --candidates 28 --weights 1 2 1 1 --method compare --iterations 500 --seed 42 --exact-probabilities
m optimize --numbers $(seq 1 8) --games 3 --candidates 28 --weights 1 2 1 1 --method exact --seed 42 --exact-probabilities
m ml --start 41 --end 3097 --models uniform bayes --lookback 20 --refit 50 --train-window 500 --bootstrap-reps 4999 --block 10 --seed 42
m simulate --trials 1000000 --workers 2 --seed 42
make -C hpc cpu
m hpc --backends python c cpp openmp --trials 1000000 --workers 2 --repeats 3
m hpc --backends c cpp openmp --trials 100000000 --workers 2 --repeats 5
m hpc --backends c cpp openmp --mode enumerate --trials 50063860 --workers 2 --repeats 2

# PR14 d618fa8: teste corrigido no mesmo snapshot, não repetir código antigo generate
PYTHON="$(command -v python)" NATIVE=1 EXACT=1 bash scripts/acceptance.sh
for s in uniform frequency recent overdue balanced diverse; do
  m generate --games 10 --strategy "$s" --seed 42
done

# PC PR15 7027e81, ambiente GPU
export CUBLAS_WORKSPACE_CONFIG=:4096:8 OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2
make -C hpc cpu
make -C hpc cuda NVFLAGS="-O3 -std=c++17 -arch=sm_89"
MEGASENA_TEST_CUDA=1 python -m unittest discover -s tests -v
m ml --start 41 --end 3097 --models uniform bayes logistic forest mlp xgboost lstm gru transformer ensemble --device cuda --lookback 20 --refit 50 --train-window 500 --epochs 5 --bootstrap-reps 4999 --block 10 --seed 42
m ml --start 41 --end 3097 --models uniform xgboost lstm gru transformer --device cpu --lookback 20 --refit 50 --train-window 500 --epochs 5 --bootstrap-reps 4999 --block 10 --seed 42
m anomaly --start 21 --end 3097 --train-window 500 --seed 42
m optimize --games 10 --candidates 300 --weights 1 2 1 1 --method milp --seconds 300 --exact-probabilities --seed 42
m optimize --numbers $(seq 1 12) --games 10 --candidates 300 --weights 1 2 1 1 --method milp --seconds 300 --exact-probabilities --seed 42
m hpc --backends python c cpp openmp cuda --trials 1000000 --workers 2 --repeats 3
m hpc --backends c cpp openmp cuda --trials 100000000 --workers 2 --repeats 5
m hpc --backends c cpp openmp cuda --mode enumerate --trials 50063860 --workers 2 --repeats 3
for w in 1 2 4 8 16; do
  m hpc --backends c openmp --trials 100000000 --workers "$w" --repeats 5
done
```

## Falhas e gates

- Rodada Stargate: 6 generate falharam com UnboundLocalError: TOTAL (import local no ramo HPC); PR14 remove sombreamento, testes seis estratégias, 6/6 aprovadas com 10 jogos por estratégia. Não mascarar falha original. 75 testes gerais (66 pass, 9 skip); após compilar nativos 7 (5 pass, 2 skip).
- PC original: primeira cópia de backup falhou por arquivo ausente; repetição verificou digest. PyTorch CUDA e dependências OK. Aceite anterior 75 (74 pass, 1 skip); PR15 teste ML 11/11, aceite geral 77 (76 pass, MPI skip). Aviso MLP de não convergência e fork em processo multithread nos logs; não suprimir. Testes HTTP 4xx esperados. MILP reduzido limite de tempo não é falha de execução, mas não provou ótimo.
- CI PR14/15 push e PR concluíram com sucesso. Não afirmar que CI testou GPU física; essa evidência vem do PC. MPI e finanças indisponíveis. Fonte oficial XLSX real, validação prospectiva e serviços continuam pendentes.

## Arquivos brutos

Os originais, fornecidos pelo autor, incluem todo JSON (inclusive probabilidades por concurso), CSV, logs, versões, status, SHA256SUMS. O repositório contém as tabelas e gráficos derivados e manifesto. Para conferir e copiar os três ZIPs exatos do Windows Downloads para o diretório de evidências:

```bash
python3 scripts/verify-experiment-evidence.py /mnt/c/Users/spero/Downloads
# Opcional: depois de revisar informações de ambiente e caminhos pessoais, autorize a cópia:
python3 scripts/verify-experiment-evidence.py /mnt/c/Users/spero/Downloads --copy
git status --short
# Revise, então adicione somente docs/experiments/2026-12-11-12/evidence/*.zip.
```

O verificador não extrai caminhos do ZIP, não modifica o conteúdo, não sobrescreve arquivo divergente e não faz push. O manifesto vincula os originais por SHA-256, não afirma que estejam presentes no remoto até confirmação. Arquive os backups SQLite separadamente.
