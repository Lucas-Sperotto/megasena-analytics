# Histórico de versões
## 1.0.0rc1 — candidata
- Dashboard de campanhas científicas versionadas: navegação por seções, ranking ML, calibração, gráficos SVG e exportação CSV/manifesto, mantendo base histórica separada do banco atual. Protocolo de pesquisa preditiva prospectiva e auditoria de integração.
- Campanha experimental 11–12/12/2026: relatório consolidado, CSV, SVG, carteira retrospectiva, protocolos e manifesto/verificador dos três ZIPs (102 hashes); sem release estável ou alegação de vantagem preditiva.
- Seleção explícita de dispositivo no comando ML (`--device cpu|cuda|auto`), PyTorch e treino XGBoost, metadados de dispositivo e teste físico opt-in. CPU permanece padrão. CUDA explícito não permite fallback silencioso de treinamento; predição XGBoost com dados no host pode envolver transferências.
- Correção da rodada física Stargate de 11/12/2026: remoção do sombreamento de TOTAL no CLI, regressão das seis estratégias generate; instalação com ambiente separado e sondagem isolada de imports científicos (SIGILL). Não habilita CUDA no PyTorch nem altera serviços.
- Operação local, instalação, saúde, backup/restauração, manuais e unidades systemd.
- Revisão da auditoria de 07/12/2026: cabeçalhos XLSX, sementes de Monte Carlo, escalabilidade HPC, proveniência, CLI somente leitura, classes raras, Host local, dependências, testes e documentação.
## 0.9 — auditoria e aceite
## 0.8 — automação e recuperação por etapa
## 0.7 — dashboard científico
## 0.6 — ML e calibração cronológica
## 0.5 — C/C++, OpenMP, MPI, CUDA e Slurm
## 0.4 — cobertura combinatória e MILP
## 0.3 — backtesting, bootstrap e risco econômico
## 0.2 — XLSX, revisões e inferência estatística
## 0.1 — aquisição, estatística e simulação
Os marcos anteriores são histórico de desenvolvimento, não releases estáveis publicadas.

## Correções pós-auditoria — 12/12/2026

- Corrige manual de instalação e documentação de CPU/CUDA, restringe ignore de data à raiz e ambientes virtuais locais; atualização de PyTorch sujeita a validação manual.
- Registra fundamentos científicos v2 e requisitos verificáveis, sem alterar resultados históricos ou ativar serviços.
