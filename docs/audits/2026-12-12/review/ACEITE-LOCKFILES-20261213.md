# Aceite dos lockfiles v1.1 — 13/12/2026

Fonte: pacote aceite-lockfiles-v11.tar.gz, 18645 bytes, SHA-256 6b07d8805cbafce249f46b42e03374aaeb645ef1f16b0482ea600198478bb057. Foram lidos 53 arquivos regulares, sem extrair executáveis. Conferência do conteúdo do TAR, não execução remota. Os wheels e venvs foram excluídos do TAR pelo autor.

| Perfil | Wheels | Bytes de wheels declarados | Testes aprovados / total | Skips | Duração (s) |
|---|---:|---:|---:|---:|---:|
| science | 14 | 64800985 | 80/86 | 6 | 17.695 |
| full-cpu | 25 | 312126758 | 83/86 | 3 | 14.290 |
| cuda | 41 | 2907407758 | 85/86 | 1 | 18.515 |

São 80 entradas de manifesto, 43 artefatos distintos por nome/versão/hash. Em cada perfil: status complete, pip check sem conflitos, log registra instalação em venv novo com --no-index --require-hashes --force-reinstall e término com sucesso. Os 80 registros do lock coincidem em nome, versão e SHA-256 com wheels.json; installed.json coincide integralmente em nome e versão. Os seis arquivos lock/manifesto publicados em locks/v1.1/linux-x86_64-cp312 têm os mesmos objetos Git calculados sobre os bytes originais do TAR. Os hashes de cada arquivo estão no SHA256SUMS.txt da pasta.

Science e CUDA executados em a6e090c8aa9003233c16b05f0e03b50ebb2bf7e1; Full CPU em 15dd15c8270a1e3d274f570ea5f6d47ad56a4d90. Ambas revisões estão integradas na PR25. CPython 3.12.3 Linux x86_64 WSL2 glibc2.39; não são locks universais ou para Xeon/Python3.14. Os wheels reutilizados não foram recebidos neste TAR: não se recalcularam seus bytes aqui, a validação física foi feita pelo pip no MyHoneyBee. O inventário não prova a origem de wheels do ambiente histórico. Não afirma ausência de vulnerabilidades.

Full CPU: torch 2.9.1+cpu, xgboost-cpu 3.4.1, sem NVIDIA ou Triton. Log confirma USE_CUDA=False, USE_NCCL=False e USE_OPENMP=True. CUDA: torch 2.9.1+cu130 e xgboost 3.4.1; 41 pins originais, disponibilidade de GPU verificada, testes CUDA nativo e ML passaram. Science: skips Parquet, CUDA nativo, MPI, PyTorch, ML CUDA e XGBoost. Full CPU: skips CUDA nativo, MPI e ML CUDA. CUDA: apenas MPI skip. Avisos de convergência de MLP e depreciação não equivalem a falhas. Total de 248 aprovações em 258 execuções de testes (não 248 testes distintos), dez skips, zero falhas.

Gate AUD-16: aprovado no escopo dos perfis físicos documentados (core sem dependência de runtime; science/full-cpu/cuda Linux x86_64 CPython3.12). CI verifica os arquivos publicados e testa instalação science com hashes; full-cpu e CUDA dependem do aceite físico, não se afirma que a CI executou GPU ou reinstalou todos os perfis. A confirmação da CI desta PR é condição para merge. Preservar wheelhouses fora do Git e conferir hashes ao restaurar. Não repetir testes físicos apenas por atualização documental. Permanecem gates de custódia dos arquivos originais, governança e release, além dos achados científicos e MPI distribuído.
