# AUDITORIA INTEGRAL INDEPENDENTE — MEGA-SENA ANALYTICS

| Campo | Valor |
| --- | --- |
| Repositório | https://github.com/Lucas-Sperotto/megasena-analytics |
| Autor do projeto | Lucas Kriesel Sperotto |
| Commit auditado | `4e289da2eba1d89166ec8928865dbeffe18d8436` (main, 12/12/2026 12:37:59 −03:00) |
| Data da auditoria | 12/12/2026 |
| Auditor | Claude (Anthropic), execução isolada em sandbox Linux |
| Natureza | Auditoria técnica e científica independente, crítica e orientada à refutação |
| Restrições cumpridas | Nenhum merge, push, exclusão de branch, release, alteração de serviço, de base histórica ou de resultado publicado. Todo código foi executado em cópia isolada. |

## Legenda epistemológica

Cada afirmação relevante deste relatório traz uma etiqueta:

| Etiqueta | Significado |
| --- | --- |
| **[FATO]** | Fato verificado diretamente (código, Git, arquivo, cálculo exato). |
| **[REPRODUZIDO]** | Resultado publicado pelo projeto que esta auditoria regenerou de forma independente, com valor idêntico ou compatível. |
| **[INFERÊNCIA]** | Conclusão derivada de evidência verificada por raciocínio explícito. |
| **[HIPÓTESE]** | Explicação plausível ainda não testada. |
| **[SUSPEITA]** | Indício que requer verificação adicional antes de qualquer conclusão. |
| **[PROPOSTA]** | Recomendação do auditor. |
| **[NÃO VERIFICÁVEL]** | Item ao qual a auditoria não teve acesso; nenhuma conclusão é afirmada. |

## Ambiente da auditoria

Sandbox Linux x86-64 com 2 vCPUs e 7 GiB de RAM, sem GPU. Python 3.13.18, GCC 13.3.0, clang-tidy, Valgrind, NumPy 2.5.3, SciPy 1.18.1, scikit-learn 1.9.1, openpyxl 3.1.5, defusedxml 0.7.1, pandas, pytest, ruff 0.16.9 e mypy 2.3.1. **Indisponíveis:** PyTorch, XGBoost, PyArrow, MPI, CUDA e acesso autenticado à API do GitHub. A instalação de pacotes estava bloqueada, então nada foi instalado. Os itens que dependem dessas ferramentas foram revisados por inspeção e marcados como **[NÃO VERIFICÁVEL]** quando não puderam ser executados.

A base histórica não faz parte do repositório (`data/` e `*.sqlite` estão no `.gitignore`). Para reproduzir os experimentos, a auditoria obteve o histórico em três compilações públicas de terceiros no GitHub e reconstruiu uma base SQLite isolada. O SHA-256 normalizado dessa base coincidiu exatamente com o `dataset_sha256` do manifesto da campanha (ver §10).

---

# 1. Sumário executivo

**Parecer em uma frase:** o projeto é cientificamente honesto e tecnicamente reprodutível nos pontos que foi possível testar. Os números centrais da campanha de 11–12/12/2026 foram regenerados bit a bit, sem erro de cálculo encontrado. As fragilidades estão na **interpretação** (sensibilidade a escolhas de análise, não estacionariedade, poder estatístico do protocolo futuro), na **apresentação de benchmarks** e em **inconsistências operacionais e documentais**. Não há nenhum indício de capacidade preditiva aproveitável, e a matemática mostra que, mesmo que o desvio observado fosse real, o ganho máximo possível seria desprezível.

## 1.1 Principais constatações

1. **[REPRODUZIDO] Integridade da base.** O histórico congelado de 3.097 concursos (11/03/1996 a 10/12/2026, 18.582 dezenas) tem `dataset_sha256 = d963a69d…163a`, idêntico ao de uma compilação independente de terceiros. Duas outras compilações parciais concordam em 100% das dezenas. A confirmação contra a fonte oficial da CAIXA continua **[NÃO VERIFICÁVEL]** nesta auditoria.
2. **[REPRODUZIDO] Inferência.** Com o código do projeto (49.999 réplicas, seed 42), os três valores-p globais e os ajustes de Holm saíram idênticos: uniformidade p = 0,00344, Holm = 0,01032. Uma implementação independente em C, com 1.000.000 de réplicas e outro gerador (xoshiro256**), deu p = 0,00332 ± 0,00006. A aproximação assintótica corrigida deu 0,00325 e o teste de razão de verossimilhança do modelo q(S) deu 0,00275. **A rejeição da uniformidade marginal é robusta.**
3. **[FATO] O tamanho do efeito é pequeno.** O excesso de desvio quadrático em relação ao esperado sob H0 corresponde a um desvio relativo RMS de cerca de 4,1% por dezena (IC95% aproximado de 2,0% a 5,9%). O ganho máximo teórico em Brier para qualquer preditor marginal, mesmo um oráculo que conhecesse os desvios verdadeiros, é de cerca de 1,7×10⁻⁵ (0,019%).
4. **[INFERÊNCIA] A rejeição não é estável no tempo.** A primeira metade do histórico é compatível com uniformidade (p = 0,32); a segunda metade não (p = 7,5×10⁻⁵). O excesso da dezena 10 não aparece nos concursos 1–1000 (homogeneidade p = 0,008); o déficit da dezena 26 é estável (p = 0,58). Uma varredura de ponto de mudança calibrada por permutação deu p ≈ 0,051, com máximo perto do concurso 1751 (out/2015). Tudo isso é exploratório.
5. **[FATO] Uma conclusão depende de escolha de análise.** O teste de interseções consecutivas foi alterado na revisão RC1 para agrupar 4, 5 e 6 acertos em "4+". Com o agrupamento, p = 0,10 (não rejeita). Sem ele (versão anterior), p = 0,0025 (Monte Carlo independente com 10⁶ réplicas), o que rejeitaria também após Holm. A diferença decorre de um único evento: os concursos 308 e 309 (out/2001) compartilham **cinco** dezenas, algo com probabilidade de cerca de 2% em todo o histórico sob H0. A documentação não expõe essa sensibilidade.
6. **[REPRODUZIDO] IA.** Seis dos dez modelos (uniforme, Bayes, logística, random forest, MLP e ensemble) foram reproduzidos bit a bit com scikit-learn 1.9.1: Brier, log loss, intervalos bootstrap e bins de calibração idênticos. Os escores do Isolation Forest também saíram idênticos. Os outros quatro (XGBoost, LSTM, GRU e Transformer) são **[NÃO VERIFICÁVEL]** aqui.
7. **[FATO] + [INFERÊNCIA] Por que todos perdem para o uniforme.** A diferença de Brier se decompõe exatamente em ΔB = A − 2C, em que A é o desvio quadrático médio das previsões em relação a 0,1 (ruído) e C é a covariância com o resultado (sinal). Em todos os modelos, A ≫ 2C: as inclinações de calibração C/A ficam entre −0,01 e 0,11, quando o ideal seria 1. Mesmo com o encolhimento ótimo escolhido depois de ver os dados, o melhor ganho possível do Bayes seria de 1,1×10⁻⁶. **Não é erro de implementação: é ausência de sinal explorável somada à variância de estimação.** Os modelos profundos, além disso, mostram indícios fortes de subtreino (cerca de 80 passos de Adam por retreino, sem inicialização do viés de saída em logit(0,1)).
8. **[FATO] Otimização é cobertura, não previsão.** Provou-se, e confirmou-se por enumeração completa dos 50.063.860 sorteios, que para m jogos a probabilidade de pelo menos uma quadra ou melhor é no máximo m·21.790/C(60,6), com igualdade se e somente se os jogos se cruzam dois a dois em no máximo uma dezena. A carteira de seis jogos registrada atinge esse máximo: P(≥4) = 130.740/50.063.860. Restringir o universo a 12 ou 8 dezenas **reduz** essa probabilidade em 7,3% e 10,3%, apesar de aumentar a "cobertura". O valor esperado financeiro de m jogos distintos não depende da carteira quando os prêmios são fixos.
9. **[REPRODUZIDO] HPC.** A enumeração exata e o histograma de 100 M simulações com seed 42 foram reproduzidos exatamente, e o teste de aderência às probabilidades exatas deu p = 0,51. **[FATO]** O executável OpenMP com uma thread é cerca de 35% mais rápido que o executável serial na enumeração neste ambiente. **[INFERÊNCIA]** Portanto, "speedups" entre binários diferentes misturam geração de código e paralelismo, o que explica o speedup superlinear de 2,56× com 2 workers publicado para o MyHoneyBee.
10. **[FATO] Git e PRs.** Todas as 17 branches não-main têm PR correspondente. Os squash merges #1–#5 preservaram as árvores exatamente. Nenhum merge introduziu alteração própria. As PRs #11 e #12 (Dependabot) mesclam sem conflito na main atual, contrariando o "mergeable=false" registrado no documento de integração. A PR #13 contém especificador inválido segundo a PEP 440 (`torch>=2.15.0+cpu`) e **não deve ser integrada**.
11. **[FATO] Operação e documentação.** `docs/ADMIN.md` manda clonar `feat/scientific-lab-v1.0`, branch que contém o bug `UnboundLocalError: TOTAL` do comando `generate`, reproduzido nesta auditoria. `docs/ML.md` afirma que treino em GPU não é suportado, o que contradiz a PR #15. Os ZIPs com as evidências brutas (inclusive as previsões individuais) **não estão no repositório**; o manifesto apenas os referencia.
12. **[INFERÊNCIA] O protocolo prospectivo proposto está subdimensionado.** Na simulação honesta de um e-processo pré-registrado, supondo que o desvio estimado seja real, a probabilidade de confirmação em 200 concursos foi de 0,7%, em 1.000 concursos de 44% e em 2.000 concursos de 82%. A mediana foi de cerca de 1.135 concursos, aproximadamente 7,5 anos no ritmo atual de cerca de 150 sorteios por ano.

## 1.2 Números-chave reproduzidos

| Grandeza | Publicado | Esta auditoria | Situação |
| --- | --- | --- | --- |
| `dataset_sha256` | d963a69d…163a | d963a69d…163a (fonte terceira) | **[REPRODUZIDO]** |
| Estatística de uniformidade | 84,9615757184372 | 84,9615757184372 | idêntico |
| p Monte Carlo (49.999) / Holm | 0,00344 / 0,01032 | 0,00344 / 0,01032 (código do projeto); 0,00332 (C, 10⁶ réplicas) | idêntico / compatível |
| Interseções (agrupado) | 7,6387 / p 0,1035 | 7,6387 / p 0,1035 (projeto); 0,10335 (C) | idêntico |
| max_lag1 | 20,96 / p 0,05816 | 20,96 / 0,05816 (projeto); 0,05713 (C) | idêntico / compatível |
| Testes binomiais (26, 10, 21, 55, 53, 15) | ver CSV | diferença < 10⁻¹³ | idêntico |
| Pares: menor Holm / menor BH | 0,954428 / 0,513845 | 0,954428 / 0,513845 | idêntico |
| Backtest (464.400 jogos) | médias, histogramas, IC | idênticos bit a bit | **[REPRODUZIDO]** |
| ML: uniforme, Bayes, logística, forest, MLP, ensemble | Brier, log loss, IC, calibração | idênticos bit a bit | **[REPRODUZIDO]** |
| Otimização U8 / U12 / U60 (heurísticas) | 156/184/184/184; 514/598/619/598; 756/760/760/760 | idênticos | **[REPRODUZIDO]** |
| Enumeração exata | 25827165, 18975060, 4743765, 496080, 21465, 324, 1 | idêntico | **[REPRODUZIDO]** |
| Nativo 100M, seed 42 | 51579088 … 639, 1 | idêntico | **[REPRODUZIDO]** |
| Python `simulate` 1M | 515513 … 8, 0 | idêntico | **[REPRODUZIDO]** |
| Backtest com semente única (4+ por estratégia) | 9, 9, 5, 4, 17, 5 | idêntico | **[REPRODUZIDO]** |
| Isolation Forest (top 5 de 3.077 escores) | 2900, 1300, 2052, 2508, 25 | idêntico até a última casa | **[REPRODUZIDO]** |
| Carteira de 6 jogos: ≥4 / ≥5 / 6 | 130.740 / 1.950 / 6 | 130.740 / 1.950 / 6 (força bruta) | **[REPRODUZIDO]** |

## 1.3 Problemas prioritários

| ID | Gravidade | Resumo |
| --- | --- | --- |
| AUD-02 | alta | A conclusão do teste de interseções muda com o agrupamento 4+ (p 0,10 contra 0,0025), e a sensibilidade não é divulgada. |
| AUD-03 | média | A rejeição global concentra-se na segunda metade do histórico; o excesso da dezena 10 não é estável. |
| AUD-30 | média | O protocolo prospectivo de 200 concursos tem poder de cerca de 1%. |
| AUD-31 | média | A data de commit não é carimbo temporal confiável para pré-registro. |
| AUD-22 | média | As evidências brutas (ZIPs) estão ausentes; quatro modelos não podem ser verificados por terceiros. |
| AUD-04 | média | ADMIN.md aponta para uma branch desatualizada com bug reproduzido. |
| AUD-12 | média | Comparação de speedup entre binários diferentes mistura geração de código e paralelismo. |
| AUD-16 | média | Não há lockfiles; o ambiente validado fisicamente difere do instalado pela CI. |
| AUD-07 | média | Bins fixos de 0,1 tornam a calibração pouco informativa. |
| AUD-08 | média | Indícios fortes de subtreino dos modelos profundos. |
| AUD-01 | média | PR #13 com requisito inválido (PEP 440). |
| AUD-10 | média | "Ganho de cobertura" é apresentado sem mostrar a perda de probabilidade no universo reduzido. |

A lista completa, com 43 itens, está no §15.

## 1.4 Pontos fortes verificados

- Modelo nulo correto, com Monte Carlo sem reposição dentro de cada concurso. O projeto evita o qui-quadrado ingênuo, que superestimaria o valor-p em cerca de 4,6 vezes (0,0151 contra cerca de 0,0033).
- Avaliação walk-forward sem vazamento temporal, verificada por inspeção, por teste e por reprodução exata.
- Determinismo exemplar: todos os experimentos determinísticos foram reproduzidos bit a bit em outra máquina, outro sistema operacional, outra versão do Python e outra versão do scikit-learn.
- Linguagem científica cautelosa: o projeto não afirma previsão, fraude ou lucro.
- Dashboard defensivo: escape HTML, allowlists, O_NOFOLLOW, validação do Host e CSP restritiva. Os 18 ataques testados foram bloqueados.
- Código nativo compila com `-Werror -Wconversion -Wshadow -Wpedantic` e passa limpo em ASan e UBSan.

---

# 2. Inventário completo do repositório

**[FATO]** O repositório tem 113 arquivos versionados e 5.686 linhas no total. O inventário completo, com SHA-256, tamanho, último commit e situação de auditoria de cada arquivo, está em `INVENTARIO_REPOSITORIO.csv`.

| Categoria | Arquivos | Observação |
| --- | --- | --- |
| Código Python (`megasena/`) | 18 | 2.367 linhas, densas (várias instruções por linha) |
| Testes (`tests/`) | 11 | 79 testes neste ambiente |
| Código nativo (`hpc/native/`) | 5 | kernel.h, cli.h, cpu.c (C/C++/OpenMP), mpi.c, cuda.cu |
| Build e Slurm (`hpc/`) | 9 | Makefile e 8 modelos `.slurm` |
| Scripts | 4 | install, daily, acceptance, verify-experiment-evidence |
| CI/CD | 3 | ci.yml, cuda-compile.yml, dependabot.yml |
| systemd | 3 | modelos desativados |
| Documentação (15 em `docs/` e 7 na raiz, incluindo LICENSE, CITATION.cff e .gitignore) | 22 | Mistura de português e inglês |
| Campanha 2026-12-11-12 | 30 | 3 MD, manifesto, 16 CSV, 9 SVG, evidence/README |
| Dependências e configuração | 8 | 6 requirements, pyproject.toml, config/pipeline.json |

## 2.1 Arquivos esquecidos, código morto e funcionalidades incompletas

- **[FATO] Código morto ou sem efeito:** `ops.backup` tem `except BaseException: raise`, que não faz nada (ops.py:74–76). Há a variável `au` não usada (`__main__.py:87`), imports não usados (`hashlib` em ml.py:2 e ops.py:3, `closing` em data.py:11, `Path` em web.py:5, além de 6 em testes) e um `import defusedxml` usado apenas como verificação de presença (bulk.py:78).
- **[FATO] Funcionalidades incompletas, reconhecidas pelo próprio projeto:** MPI nunca executado fisicamente; validação contra fonte oficial independente; módulo financeiro sem dados validados; integração com Cloudflare Access; avaliação prospectiva.
- **[FATO] Branches remanescentes:** 17 branches não-main permanecem no remoto, todas integradas exceto as três do Dependabot. Não foram apagadas, por restrição desta auditoria.
- **[FATO] Ausências relevantes:** não há tags nem releases (coerente com o status RC), nem dados brutos (por desenho), nem os ZIPs de evidência (pendentes de importação).
- **[FATO]** Os 42 links relativos em arquivos Markdown resolvem para arquivos existentes. Nenhum link quebrado.

---

# 3. Commit auditado

**[FATO]** O commit auditado é `4e289da2eba1d89166ec8928865dbeffe18d8436`, um merge de `f398121` (PR #17) sobre `e46adb8`, assinado por "Sperotto <sperotto.lucas@outlook.com>" em 12/12/2026 12:37:59 −03:00. A main tem 23 commits, de `b84d83a` (Initial commit, 07/12/2026) a `4e289da`, todos do mesmo autor. As três PRs do Dependabot estão fora da main. A versão declarada é `1.0.0rc1`, coerente em `megasena/__init__.py`, CITATION.cff e README.

---

# 4. Mapa de branches e pull requests

**Fontes:** `git fetch` de `refs/heads/*`, `refs/pull/*/head` e `refs/pull/*/merge` (leitura anônima), a página pública de PRs (3 abertas, 14 fechadas) e a página da PR #13. A API do GitHub não estava disponível: o token do ambiente é inválido e o anexo com credenciais foi bloqueado pela política de execução. As páginas da PR #7 e de Issues **não puderam ser lidas** por limite do serviço de busca (não do GitHub) e são **[NÃO VERIFICÁVEL]**.

| PR | Branch | Head | Integração na main | Evidência |
| --- | --- | --- | --- | --- |
| #1 | feat/scientific-lab-v0.1 | b03e3b2 | squash → bba0208 | árvore idêntica **[FATO]** |
| #2 | feat/scientific-lab-v0.2 | 6444895 | squash → d0b6fcd | árvore idêntica (2 commits) **[FATO]** |
| #3 | feat/scientific-lab-v0.3 | 6ceb3b8 | squash → d7b6bcf | árvore idêntica **[FATO]** |
| #4 | feat/scientific-lab-v0.4 | 2c92f77 | squash → 0e35d8d | árvore idêntica **[FATO]** |
| #5 | feat/scientific-lab-v0.5 | 11e50d4 | squash → efd4b08 | árvore idêntica **[FATO]** |
| #6 | feat/scientific-lab-v0.6 | 770fd76 | ancestral da main via 7969db0 | head ancestral **[FATO]**; estado "mesclada" segundo o doc **[NÃO VERIFICÁVEL]** |
| #7 | feat/scientific-lab-v0.7 | 5f3f165 | ancestral via 7969db0 | head ancestral **[FATO]**; "fechada sem merge" segundo o doc |
| #8 | feat/scientific-lab-v0.8 | 1fbf915 | ancestral via 7969db0 | idem |
| #9 | feat/scientific-lab-v0.9 | 7d54509 | ancestral via 7969db0 | idem |
| #10 | feat/scientific-lab-v1.0 | cd2ed2f | merge 7969db0 | merge sem alteração própria **[FATO]** |
| #11 | dependabot/…/setup-python-7.1.0 | 8a964e6 | **aberta** | mescla limpa na main atual **[FATO]** |
| #12 | dependabot/…/checkout-7.0.1 | 1111eb7 | **aberta** | mescla limpa na main atual **[FATO]** |
| #13 | dependabot/pip/torch-gte-2.15.0cpu-and-lt-3 | ddba032 | **aberta** | especificador inválido **[FATO]** |
| #14 | fix/stargate-physical-validation-20261211 | d618fa8 | merge d6501cd | sem alteração própria **[FATO]** |
| #15 | feat/ml-cuda-device-20261212 | 7027e81 | merge 0607343 | sem alteração própria **[FATO]** |
| #16 | docs/experimental-campaign-20261212 | f107b60 | merge e46adb8 | sem alteração própria **[FATO]** |
| #17 | feat/campaign-dashboard-20261212 | f398121 | merge 4e289da | sem alteração própria **[FATO]** |

## 4.1 Respostas às nove perguntas

1. **Toda branch tem PR?** Sim. As 17 branches não-main correspondem, por SHA do head, às PRs #1–#17. **[FATO]**
2. **Há commits fora da main?** Só os das PRs #11–#13 (um commit cada), os commits pré-squash de #1–#5 (com conteúdo integralmente presente) e os refs de teste de merge gerados pelo GitHub. Nenhuma funcionalidade perdida. **[FATO]**
3. **PRs fechadas sem merge foram incorporadas por outras?** Sim. Os heads de #6–#9 são ancestrais de `cd2ed2f`, integrado pelo merge `7969db0` da PR #10. **[FATO]** O estado exato de cada uma na interface do GitHub (merged ou closed) é **[NÃO VERIFICÁVEL]**.
4. **Squash merges preservaram o conteúdo?** Sim: `git diff` entre o head de cada branch e o commit de squash é vazio nas cinco PRs. **[FATO]**
5. **Algum merge introduziu conflito ou regressão?** Não. Nos merges 7969db0, d6501cd, 0607343, e46adb8 e 4e289da, o primeiro pai é ancestral do segundo e a árvore do merge é idêntica à do segundo pai. Nenhum "evil merge". **[FATO]**
6. **Há dependências desatualizadas ou vulneráveis?** As actions estão fixadas por SHA em v4.2.2 (checkout) e v5.6.0 (setup-python); o Dependabot propõe v7.x. Os requisitos Python são faixas sem hash nem lockfile. A auditoria de vulnerabilidades (pip-audit, alertas do Dependabot) é **[NÃO VERIFICÁVEL]** aqui. Ver AUD-16.
7. **As PRs do Dependabot podem ser integradas com segurança?** #11 e #12: provavelmente sim, depois de rebase com `@dependabot rebase` e CI verde na main atual, já que mesclam sem conflito. #13: **não**, ver §4.2.
8. **Há workflows inconsistentes ou testes obrigatórios ausentes?** O lint usa só quatro regras (E9, F63, F7, F82) e o ruff não está fixado. A imagem CUDA da CI manual é 12.6.3, enquanto o ambiente físico usou o toolkit 13.0. Não há análise de segurança (CodeQL), relatório de cobertura nem teste de calibração estatística. A proteção de branch e os checks obrigatórios são **[NÃO VERIFICÁVEL]**.
9. **A versão é candidata a release estável?** **Ainda não** (ver §18): os gates G01–G10 estão pendentes, há documentação operacional incorreta (AUD-04), evidências brutas não publicadas (AUD-22) e nenhum lockfile (AUD-16).

## 4.2 PRs #11, #12 e #13 em detalhe

- **#11 (setup-python 5.6.0 → 7.1.0) e #12 (checkout 4.2.2 → 7.0.1).** Alteram só as linhas `uses:` dos workflows, com fixação por SHA mantida. **[FATO]** `git merge-tree --write-tree origin/main pr/N` termina sem conflito para as duas. **[FATO]** O GitHub gerou `refs/pull/11/merge` e `refs/pull/12/merge` às 15:32 UTC de 12/12/2026 sobre a base `e46adb8`. **[INFERÊNCIA]** O "mergeable=false" registrado em `docs/INTEGRATION-AUDIT-20261212.md:12–13` provavelmente reflete o estado transitório `null`/`false` que a API devolve enquanto calcula a mesclabilidade. Não é conflito real.
- **#13 (torch `>=2.3,<3` → `>=2.15.0+cpu,<3`).** **[FATO]** Com `packaging` 26.3, `Requirement("torch>=2.15.0+cpu,<3")` lança `InvalidRequirement: Local version label can only be used with == or != operators`. A PEP 440 proíbe rótulos locais (`+cpu`) em `>=`. Integrar a PR quebraria `pip install -r requirements-deep.txt`, o job `ml-deep` e o perfil `full` do instalador. **[INFERÊNCIA]** A faixa atual `>=2.3,<3` já permite 2.15, então a PR não traz benefício funcional. O risco real é outro: a CI instala a versão mais nova da faixa, enquanto a validação física usou torch 2.9.1+cu130 (ver AUD-16). **[PROPOSTA]** Fechar a #13. Se for desejável elevar o piso, usar `torch>=2.15,<3` (sem rótulo local) e manter um lockfile por perfil.

---

# 5. Auditoria matemática

## 5.1 Combinatória e distribuição hipergeométrica — [FATO]

C(60,6) = 50.063.860. Para um jogo fixo e um sorteio uniforme sem reposição, o número X de acertos segue P(X=k) = C(6,k)·C(54,6−k)/C(60,6):

| k | Sorteios favoráveis | P(X=k) |
| --- | --- | --- |
| 0 | 25.827.165 | 0,5158844124 |
| 1 | 18.975.060 | 0,3790171193 |
| 2 | 4.743.765 | 0,09475427983 |
| 3 | 496.080 | 0,009908944296 |
| 4 | 21.465 | 4,287523974×10⁻⁴ |
| 5 | 324 | 6,471734301×10⁻⁶ |
| 6 | 1 | 1,997448858×10⁻⁸ |

P(X≥4) = 21.790/C(60,6) = 4,3524×10⁻⁴; P(X≥5) = 325/C(60,6). E[X] = 0,6 e Var[X] = 6·0,1·0,9·(54/59) = 0,494237. As fórmulas de `METHODOLOGY.md`, `EVALUATION.md`, `analysis.probability` e `hpc.expected_histogram` estão corretas. A enumeração exata reproduz esses números (§9).

## 5.2 Dependência entre dezenas e estrutura de covariância — [FATO]

Seja 1ᵢ o indicador de que a dezena i é sorteada num concurso. Sob H0, P(1ᵢ=1) = 0,1, Var(1ᵢ) = 0,09 e Cov(1ᵢ,1ⱼ) = 30/3540 − 0,01 = −0,0015254 para i ≠ j. Como Σᵢ1ᵢ = 6 é constante, a matriz de covariância das contagens em n concursos é Σ = n[(a−b)I + bJ], com a = 0,09 e b = −0,0015254. Seus autovalores são 0 (direção do vetor 1) e n(a−b) = 0,0915254·n (multiplicidade 59). Daí, para a estatística de Pearson X² = Σ(cᵢ − n/10)²/(n/10):

- E[X²] = 60·0,9 = 54 (e não 59);
- assintoticamente, X²·(59/54) ~ χ²₅₉.

Os autovalores calculados numericamente conferem: 0 e 0,9152542373 = 54/59. **Consequência:** o teste qui-quadrado multinomial ingênuo (59 graus de liberdade, sem correção) é conservador. Na base real ele dá p = 0,0151, contra cerca de 0,0033 da calibração correta. O projeto evita esse erro corretamente ao usar Monte Carlo sem reposição.

## 5.3 Carteiras: união de eventos, inclusão-exclusão e cobertura — [FATO]

**Teorema (exclusividade).** Sejam T₁,…,T_m jogos distintos e Aᵢ = {|S ∩ Tᵢ| ≥ 4}. Se |Tᵢ ∩ Tⱼ| ≤ 1, então Aᵢ ∩ Aⱼ = ∅.
*Demonstração.* Se S ∈ Aᵢ ∩ Aⱼ, então |S| ≥ |S∩Tᵢ| + |S∩Tⱼ| − |Tᵢ∩Tⱼ| ≥ 4 + 4 − 1 = 7 > 6, o que é absurdo. ∎

Analogamente, para Bᵢ = {|S∩Tᵢ| ≥ 5}, a interseção é vazia sempre que |Tᵢ ∩ Tⱼ| ≤ 3.

**Corolários.**
1. P(∪Aᵢ) ≤ Σ P(Aᵢ) = m·21.790/C(60,6), com igualdade se e somente se nenhum par de jogos compartilha 2 ou mais dezenas. O "se" vem do teorema. O "somente se" vem de que, se |Tᵢ∩Tⱼ| ≥ 2, existe S com 4 acertos em cada jogo (por exemplo, as 2 dezenas comuns mais 2 de cada jogo), então P(Aᵢ ∩ Aⱼ) > 0.
2. P(pelo menos uma quina ou sena) ≤ m·325/C(60,6), com igualdade quando os jogos se cruzam em no máximo 3 dezenas.
3. P(sena) = m/C(60,6) para quaisquer m jogos distintos.
4. Pela cota de Johnson, existem no máximo ⌊60/6·⌊59/5⌋⌋ = 110 jogos com interseções dois a dois ≤ 1. Para m ≤ cerca de 100, maximizar P(pelo menos uma quadra) é um problema de empacotamento trivial, sem relação com previsão.

**Verificação por força bruta** (programa em C do auditor, enumerando os 50.063.860 sorteios):

| Carteira | Interseção máxima | ≥4 | ≥5 | 6 | Máx. de jogos premiados com ≥4 num mesmo sorteio |
| --- | --- | --- | --- | --- | --- |
| 6 jogos registrados (`portfolio.csv`) | 1 | 130.740 = 6·21.790 | 1.950 = 6·325 | 6 | 1 |
| 10 jogos MILP (`milp_pool.csv`) | 1 | 217.900 = 10·21.790 | 3.250 | 10 | 1 |

As probabilidades publicadas em `PORTFOLIO.md` (0,261146464%, 0,003895025% e 0,000011984693%, ou "1 em 8.343.977") estão corretas. **[INFERÊNCIA]** A frase "não é … prova de ótimo global para seis jogos" (PORTFOLIO.md:3) é excessivamente cautelosa. Pelo teorema, a carteira **é** globalmente ótima para P(≥4), P(≥5) e P(6), e também para a função de cobertura com pesos (1,2,1,1) quando m = 6, cujo limite trivial de 90 + 2·120 + 90 + 36 = 456 é atingido. Essa otimalidade, porém, é compartilhada por um número astronômico de carteiras e não altera o valor esperado (AUD-11).

## 5.4 Esperança, variância e valor financeiro — [FATO]

Pela linearidade da esperança, o número esperado de jogos com exatamente k acertos é m·P(k) para **qualquer** carteira de m jogos. Com prêmios fixos por faixa, o retorno esperado não depende da escolha dos jogos. A carteira muda apenas a distribuição: a sobreposição altera a variância e a probabilidade de "nenhum prêmio". `evaluation.scenario` calcula corretamente esperança, variância e P(prejuízo) para um bilhete. **[INFERÊNCIA]** A única alavanca documentada na literatura de loterias parimutuel (análises de jogos 6/49) é o **compartilhamento de prêmios**: combinações pouco escolhidas pelos apostadores dividem menos o prêmio. Isso exigiria dados de escolhas dos apostadores, que não existem no projeto, e não altera a probabilidade de acerto.

## 5.5 Eventos raros — [FATO]

- Sena em 100 M simulações: esperado 1,997, observado 1. P(≤1 | Poisson(1,997)) = 0,41. Sem anomalia.
- Repetição de 5 ou mais dezenas entre concursos consecutivos: probabilidade por par de 325/C(60,6) = 6,49×10⁻⁶; ao longo de 3.096 pares, P(pelo menos uma) = 1,99%. O Monte Carlo independente deu 1,96%. **Ocorreu uma vez: concursos 308 (27/10/2001: 04-11-25-29-39-55) e 309 (31/10/2001: 04-11-25-39-50-55).** O evento é consistente nas três fontes terceiras usadas. **[SUSPEITA]** Por ser raro, recomenda-se conferir esses dois concursos no registro oficial (AUD-23). Não se infere nenhuma irregularidade.

## 5.6 Correção das enumerações exatas — [FATO]

`enumeration_hit` (kernel.h:47–57, hpc.py:36–44) implementa o desranqueamento lexicográfico pelo sistema combinatório. O bloco C(59−n, k−1) conta as combinações cujo próximo elemento é n, então o mapa rank → combinação é uma bijeção de [0, C(60,6)) nos subconjuntos ordenados. O teste do projeto compara os primeiros 1.000 ranks e o último com `itertools.combinations`, e o histograma completo coincide com C(6,k)·C(54,6−k). `optimization.unrank` usa o mesmo método, com teste exaustivo para 9 escolhe 6.

## 5.7 Arredondamentos e valores publicados — [FATO]

Foram conferidos: 309,7 = 3.097·6/60; +17,86% para a dezena 10 (365/309,7 − 1 = 0,17857); −19,28% para a 26; 30,84% de concursos com três pares; 42,01% com pelo menos um par consecutivo (1.301/3.097, isto é, 1.084 + 209 + 7 + 1); 51,97% sem repetição do concurso anterior; soma média de 183,057475; variância populacional da soma de 1.596,763891; 1.834.200 previsões (10·3.057·60); 464.400 jogos (5·5·6·3.096); 3,92×10⁹ simulações/s; 76,47×; 36,15×; 21,79%; 1,13%. Todos corretos.

**[FATO]** A variância **teórica** da soma, 6·(60²−1)/12·(54/59) = 1.647,0, não é informada no relatório. O valor observado é 3,1% menor; a calibração por Monte Carlo dá P(≤ observado) = 0,10, sem evidência de desvio (AUD-40).

## 5.8 Problemas matemáticos encontrados

Nenhum erro de fórmula, enumeração ou arredondamento foi encontrado. As observações de interpretação estão em AUD-10, AUD-11 e AUD-40.

---

# 6. Auditoria estatística

## 6.1 Teste global de uniformidade — formulação, modelo nulo e calibração

**Formulação. [FATO]** A estatística é X² = Σᵢ(cᵢ − n/10)²/(n/10) (`inference.py:44–55`). A hipótese nula é que cada concurso sorteia 6 dezenas uniformemente, sem reposição, de forma independente dos demais. Cada réplica sorteia `rng.sample(UNIVERSE,6)` por concurso, o que preserva exatamente a dependência negativa dentro do concurso. O valor-p é (b+1)/(R+1), com "≥". Os três testes globais são calculados nas mesmas réplicas, e o Holm é válido sob qualquer dependência. A formulação está correta.

**Adequação do modelo nulo. [INFERÊNCIA]** O modelo nulo é apropriado para a pergunta "as frequências marginais são compatíveis com sorteios equiprováveis independentes?". Ele não testa dependências entre concursos além das duas estatísticas seriais (interseções e repetição lag-1), nem a ordem de extração das bolas.

**Calibração e reprodução.**

| Método | Estatística | p (uniformidade) | Etiqueta |
| --- | --- | --- | --- |
| Código do projeto, 49.999 réplicas, seed 42 (Mersenne Twister) | 84,9615757184372 | 0,00344 (Holm 0,01032) | **[REPRODUZIDO]** idêntico |
| Monte Carlo independente em C, xoshiro256**, Fisher-Yates parcial, 10⁶ réplicas | 84,96157571844 | 0,003321 (EP ≈ 0,000058) | **[FATO]** |
| Assintótico corrigido: X²·59/54 = 92,828 ~ χ²₅₉ | — | 0,00325 | **[FATO]** |
| Razão de verossimilhança do modelo q(S) contra uniforme (59 gl) | 93,625 | 0,00275 | **[FATO]** |
| Qui-quadrado ingênuo (incorreto, conservador) | 84,96 | 0,0151 | **[FATO]** |

O valor 0,00344 do projeto está a menos de 1 erro padrão do seu próprio Monte Carlo (EP ≈ 0,00026) e é compatível com 0,00332. Holm com três testes dá cerca de 0,0100–0,0103. **A rejeição a 5% é robusta ao gerador, à implementação e ao método.**

**Viés de seleção. [INFERÊNCIA]** A família de três testes globais está no código desde a v0.2, e o teste de uniformidade não foi escolhido depois de ver os dados, então não há indício de seleção nele. As execuções preliminares (3.095 concursos com 199 réplicas; 3.097 com 9.999) aumentaram só a precisão do Monte Carlo, sem trocar o teste. Já o teste de interseções teve o protocolo alterado (§6.3).

## 6.2 Dezenas 10 e 26, Holm, BH e BY — [REPRODUZIDO]/[FATO]

| Dezena | Contagem | Frequência | IC95% Clopper-Pearson | p exato | Holm (60) | BH | BY (Benjamini–Yekutieli) | Estimativa encolhida (λ≈0,36) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 26 | 250 | 8,07% | [7,14%; 9,09%] | 0,000256 | **0,0154** | 0,0154 | 0,072 | cerca de 9,30% |
| 10 | 365 | 11,79% | [10,67%; 12,97%] | 0,00121 | 0,0713 | 0,0363 | 0,170 | cerca de 10,65% |

- A dezena 26 é significativa a 5% com controle do erro familiar (Holm) entre as 60. A dezena 10 não.
- **[FATO]** As contagens das 60 dezenas são **negativamente** dependentes, porque a soma é fixa. A condição PRDS que garante o BH não vale. O ajuste BY, válido sob dependência arbitrária, não rejeita nenhuma das duas (AUD-21). O projeto rotula o BH como exploratório, o que está correto.
- **[INFERÊNCIA]** Maldição do vencedor: as dezenas mais extremas entre 60 têm o desvio superestimado. Encolher pelo fator sinal/(sinal+ruído) ≈ 0,36 (§6.5) dá estimativas de cerca de 9,3% para a 26 e 10,65% para a 10.

## 6.3 Sensibilidade do teste de interseções ao agrupamento (AUD-02) — [FATO]

A revisão RC1 passou a agrupar 4, 5 e 6 interseções em "4+" (`inference.py:48–50`; `METHODOLOGY.md:38`).

| Versão | Estatística observada | p (Monte Carlo do auditor, 10⁶ réplicas) | Holm na família de 3 |
| --- | --- | --- | --- |
| Agrupada 0,1,2,3,4+ (RC1, publicada) | 7,6387 | 0,1033 (projeto: 0,1035) | 0,116 → não rejeita |
| Não agrupada 0–6 (anterior) | 55,33 | **0,0025** | cerca de 0,0074 → **rejeita** |

A diferença vem de uma única célula: 1 caso de 5 interseções (concursos 308/309) contra 0,0201 esperado. As duas versões são testes válidos, porque a calibração por Monte Carlo é exata para cada estatística, mas medem coisas diferentes: a versão não agrupada é sensível a repetições extremas raras. **[INFERÊNCIA]** A afirmação "interseções consecutivas não rejeitam" (README da campanha, linha 34) depende de uma escolha feita depois de análises anteriores da mesma base. Pela regra de pré-especificação, as duas versões precisam ser relatadas, e a de 5 repetições só pode ser tratada como hipótese a confirmar prospectivamente. **[NÃO VERIFICÁVEL]** Se o autor viu o p da versão não agrupada antes da mudança; a motivação registrada (células esparsas) é estatisticamente legítima.

## 6.4 Estacionariedade e pontos de mudança (AUD-03) — [FATO]/[INFERÊNCIA]

Valor-p (X² corrigido por 59/54) por período:

| Período | X² | p |
| --- | --- | --- |
| 1–1000 | 64,2 | 0,152 |
| 1001–2000 | 58,5 | 0,309 |
| 2001–3097 | 93,9 | **0,00038** |
| 1–1548 (primeira metade) | 58,0 | 0,323 |
| 1549–3097 (segunda metade) | 100,0 | **7,5×10⁻⁵** |

- Dezena 10: 92, 133 e 140 ocorrências nos três terços, ou z = −0,84, +3,48 e +3,05 contra 10%. Teste de homogeneidade χ²₂ = 9,64, **p = 0,008**. **O excesso não existe no primeiro terço.**
- Dezena 26: 76, 88 e 86 ocorrências (z = −2,53, −1,26 e −2,39). Homogeneidade p = 0,58: o déficit é estável.
- Varredura de ponto de mudança (estatística máxima de homogeneidade dos 60 marginais antes e depois de τ, com τ a cada 10 concursos, calibrada por 2.000 permutações): máximo em τ = concurso 1751 (15/10/2015), **p = 0,051**.

**[INFERÊNCIA]** A evidência de não uniformidade está concentrada na fase mais recente. Há evidência fraca e limítrofe de mudança de regime. Isso enfraquece qualquer modelo que use o histórico completo como se fosse estacionário. **[HIPÓTESE]** Mudanças de equipamento, de bolas ou de procedimento poderiam produzir regimes distintos, mas isso **não é testável** sem metadados públicos e datados. Os recortes são exploratórios (escolhidos depois de ver os dados) e não constituem confirmação.

## 6.5 Tamanho do efeito, poder e erros tipo I e II — [FATO]

- Desvio quadrático médio observado: Σ(fᵢ−0,1)²/60 = 4,572×10⁻⁵. Esperado sob H0 (ruído): 0,09/n = 2,906×10⁻⁵. **Excesso: 1,666×10⁻⁵**, ou desvio relativo RMS de 4,08%.
- IC95% para o parâmetro de não centralidade (qui-quadrado não central, 59 gl): [7,85; 70,4]. Em termos de Σdᵢ², [2,3×10⁻⁴; 2,08×10⁻³], o que corresponde a um RMS relativo de cerca de 2,0% a 5,9%.
- Poder do teste corrigido a 5% com n = 3.097, no efeito pontual: **0,82**. Com erro tipo I nominal de 5% e o efeito pontual, o erro tipo II seria de cerca de 18%.

## 6.6 Pares, trios e padrões — [REPRODUZIDO]/[FATO]

- Pares: 1.770 testes binomiais exatos com p = 15/1770 e esperado de 26,246. Maiores contagens: 05–27 e 36–53 com 43. Menor Holm 0,954 e menor BH 0,514. **Nenhum par anômalo.**
- Trios: no máximo 8 ocorrências, 28.523 trios distintos observados. Análise descritiva, coerente com o relatório.
- Paridade (número de pares por concurso): χ²₆ = 8,38, p = 0,21. O déficit em "3 pares" (955 contra 1.019,7 esperados) não é significativo no teste conjunto.
- Pares consecutivos dentro do concurso: as contagens para 0, 1, 2, 3 e 4 pares adjacentes são 1.796, 1.084, 209, 7 e 1, contra 1.793,3, 1.076,0, 211,0, 16,2 e 0,46 esperados (fórmula C(5,5−j)·C(55,6−j)). A célula j = 3 tem P(≤7 | Poisson(16,2)) = 0,0087. **[INFERÊNCIA]** É um achado *post hoc* entre dezenas de estatísticas descritivas e ilustra a multiplicidade, não um sinal.

## 6.7 Bootstrap em blocos, autocorrelação e informação mútua

- **[FATO]** O bootstrap é circular por blocos (Politis–Romano), com o concurso como unidade e blocos de 10, implementado corretamente (`evaluation.py:55–66`). Sob H0 os concursos são independentes, então o bloco é desnecessário, mas inofensivo. Os intervalos são pontuais e não corrigidos, como declarado.
- **[FATO]** O projeto **não** implementa autocorrelação por defasagem, informação mútua ou testes de pontos de mudança, embora o `PREDICTABILITY.md` os proponha.
- **[FATO, contribuição do auditor]** Teste preditivo walk-forward por martingal: para qualquer preditor pₜ determinado antes do concurso t e com Σpₜᵢ = 6, cₜ = (1/60)Σᵢ(pₜᵢ−0,1)(yₜᵢ−0,1) é uma diferença de martingal sob H0, com variância condicional exata (0,0915254/3600)·Σᵢ(pₜᵢ−0,1)². A estatística z = Σcₜ/√ΣVₜ é assintoticamente N(0,1), um teste válido de informação preditiva marginal. Resultados para os concursos 41–3097: Bayes z = 1,51 (p unilateral 0,065); frequência acumulada z = 1,42; janela de 500, z = 0,90; janela de 100, z = 2,32 (p = 0,010, uma de nove variantes exploradas; com correção de Bonferroni, cerca de 0,09). **Nenhuma evidência robusta de que o passado preveja o futuro.**

## 6.8 Explicações alternativas para a rejeição

1. Acaso, com p ≈ 0,0033 num único teste pré-especificado. Possível, mas pouco provável.
2. Não estacionariedade ou mudança de regime (§6.4), o que é compatível com os dados.
3. Diferenças físicas persistentes entre bolas: **[NÃO VERIFICÁVEL]**, exigiriam metadados de equipamento.
4. Erros de registro histórico (por exemplo, nos concursos 308/309): **[NÃO VERIFICÁVEL]** sem a fonte oficial primária. Um erro isolado não explicaria a rejeição marginal, que depende de milhares de concursos.
5. **Fraude: nenhuma evidência.** Um desvio marginal de cerca de 4% RMS não é assinatura de manipulação, e o projeto corretamente não afirma isso.

---

# 7. Auditoria de inteligência artificial

## 7.1 Reprodução — [REPRODUZIDO]

Comando reproduzido: `ml --start 41 --end 3097 --models uniform bayes logistic forest mlp ensemble --device cpu --lookback 20 --refit 50 --train-window 500 --epochs 5 --bootstrap-reps 4999 --block 10 --seed 42`. Foram 119 s neste ambiente, com scikit-learn 1.9.1 (a campanha usou 1.10.0).

| Modelo | Brier publicado = reproduzido | Log loss | IC95% ΔBrier | Calibração (bins) |
| --- | --- | --- | --- | --- |
| uniform | 0,09 | 0,3250829733914482 | [0, 0] | idêntica |
| bayes | 0,09009897430053414 | 0,32565212339006266 | idêntico | idêntica |
| logistic | 0,09002582331353641 | 0,32522576119393387 | idêntico | idêntica |
| forest | 0,09009017627373961 | 0,32557043589829693 | idêntico | idêntica |
| mlp | 0,09017819807259281 | 0,3260864411957281 | idêntico | idêntica |
| ensemble | 0,09002857407739735 | 0,32524030… | idêntico | idêntica |

Também confirmado: o Brier do Bayes foi recalculado com implementação independente em NumPy a partir das previsões Beta(1,9) e deu 0,09009897430053414. **[NÃO VERIFICÁVEL]** XGBoost, LSTM, GRU e Transformer, por falta das bibliotecas e da GPU, e porque as previsões individuais estão nos ZIPs ausentes (AUD-22). Para esses quatro, conferiu-se apenas a coerência interna: a razão ΔLogLoss/ΔBrier fica entre 5,4 e 5,8 (LSTM 5,43; Transformer 5,66; GRU 5,70), perto do valor teórico de segunda ordem 1/(2·0,09) = 5,56. A exceção é o XGBoost, com 4,75, explicável pelos seus poucos valores extremos acima de 0,2, onde termos de ordem superior pesam. Em todos os modelos, os bins somam 183.420 = 3.057·60 previsões, e as médias ponderadas da probabilidade e da frequência observada são exatamente 0,1.

## 7.2 Vazamento temporal e contaminação — [FATO]

- `features()` (ml.py:20–51): a linha t usa apenas concursos com índice menor que t. As janelas móveis são mantidas corretamente (adiciona t e remove t−w). As sequências usam os concursos t−L…t−1.
- Retreino (ml.py:171–186): o modelo usado para prever t foi treinado com alvos first…t−1, e as previsões entre retreinos usam modelos mais antigos. Sem vazamento.
- Normalização (StandardScaler) é ajustada dentro do pipeline só nas linhas de treino.
- `tests/test_ml.py::test_features_no_future` e `test_walk_forward` verificam truncagem e equivalência.
- **Conclusão:** nenhum vazamento temporal ou contaminação treino/avaliação encontrado.

## 7.3 Por que todos os modelos perdem para o uniforme

**Identidade exata. [FATO]** Para cada concurso, (y−p)² − (y−0,1)² = (p−0,1)² − 2(p−0,1)(y−0,1). Logo ΔBrier = A − 2C, com A = média de (p−0,1)² e C = média de (p−0,1)(y−0,1). Sob H0, E[C] = 0, então **qualquer** desvio das previsões em relação a 0,1 aumenta o erro esperado em exatamente A. O preditor uniforme é ótimo sob H0, e o seu Brier realizado é determinístico (exatamente 0,09 em todo concurso, porque há exatamente seis 1s).

**Decomposição das previsões reproduzidas. [FATO]**

| Modelo | ΔBrier | A (ruído) | 2C (sinal) | Inclinação C/A (ideal 1) | z martingal | Melhor ganho com encolhimento escolhido depois |
| --- | --- | --- | --- | --- | --- | --- |
| bayes | 9,90×10⁻⁵ | 1,226×10⁻⁴ | 2,37×10⁻⁵ | 0,096 | 1,51 | −1,1×10⁻⁶ |
| logistic | 2,58×10⁻⁵ | 2,81×10⁻⁵ | 2,2×10⁻⁶ | 0,040 | 0,30 | −4,5×10⁻⁸ |
| forest | 9,02×10⁻⁵ | 8,77×10⁻⁵ | −2,5×10⁻⁶ | −0,014 | −0,19 | −1,8×10⁻⁸ |
| mlp | 1,78×10⁻⁴ | 2,05×10⁻⁴ | 2,7×10⁻⁵ | 0,066 | 1,33 | −8,8×10⁻⁷ |
| ensemble | 2,86×10⁻⁵ | 3,64×10⁻⁵ | 7,8×10⁻⁶ | 0,107 | 0,92 | −4,2×10⁻⁷ |

**Cota superior teórica. [FATO]** Se as probabilidades marginais verdadeiras πᵢ fossem conhecidas (oráculo), o ganho máximo de Brier contra o uniforme seria média de (πᵢ−0,1)². A estimativa do excesso não ruidoso (§6.5) é 1,67×10⁻⁵, ou 0,019% do Brier. A variância de estimação de qualquer frequência, cerca de 0,09/n por dezena, supera esse sinal para todo n alcançável: com a janela de 500 concursos usada pelos modelos clássicos, 1,8×10⁻⁴, cerca de 11 vezes o sinal.

**Diagnóstico: em ordem de importância.**
1. **Ausência de informação preditiva aproveitável. [INFERÊNCIA forte]** Os testes por martingal não rejeitam H0 (z ≤ 1,51), e as inclinações de calibração ficam perto de zero.
2. **Variância de estimação. [FATO]** A ≫ 2C em todos os modelos.
3. **Treino inicial mínimo. [FATO]** O primeiro retreino usa só 20 concursos de treino (alvos 21–40) para prever 41–90 (`ml.py:151,173–174`). O ΔBrier no período 41–540 é 2 a 4 vezes maior que depois (AUD-09).
4. **Função objetivo. [INFERÊNCIA]** A perda BCE trata as 60 saídas como independentes e ignora que há exatamente 6 positivos. A soma 6 só é imposta depois, por deslocamento de logit, o que não é uma lei conjunta (o projeto reconhece isso).
5. **Atributos. [FATO]** Frequências cumulativas e móveis, atraso, ocorrência anterior, n/60 e paridade. Os dois últimos são identidades estáticas da dezena e permitem que modelos lineares e árvores aprendam viés por posição (AUD-39).
6. **Hiperparâmetros e convergência. [FATO]** O MLP emite `ConvergenceWarning` (100 iterações). **[INFERÊNCIA]** Para os modelos profundos, ver §7.5.
7. **Erros de implementação. [FATO]** Nenhum encontrado nos modelos reproduzidos.

## 7.4 Calibração probabilística (AUD-07) — [FATO]

`calibration()` (ml.py:116–128) usa 10 bins fixos de largura 0,1. Como quase todas as previsões ficam entre 0,08 e 0,12, praticamente toda a massa cai em dois bins, [0,0,1) e [0,1,0,2), e a tabela vira uma comparação "abaixo ou acima de 0,1". Mesmo assim os dados revelam **excesso de confiança forte**. Para o Bayes, as médias previstas de 0,0916 e 0,1079 correspondem a frequências observadas de 0,0984 e 0,1015, uma inclinação aproximada de 0,196 pelos bins e de 0,096 pelas previsões individuais. **[PROPOSTA]** Usar bins por quantis (decis da previsão), inclinação e intercepto de recalibração (regressão de y−0,1 em p−0,1 e calibração logística), diagrama de confiabilidade com IC e o teste por martingal do §6.7.

## 7.5 Modelos profundos: LSTM, GRU e Transformer (AUD-08)

**[FATO, por inspeção de ml_deep.py]** São 32 unidades ocultas e uma cabeça Linear(32,60) com inicialização padrão, otimizadas por Adam com lr de 0,002, lotes de 32 e 5 épocas. Com janela de 500 concursos, isso dá ⌈500/32⌉·5 = 80 passos por retreino, e menos nos retreinos iniciais. O viés de saída começa perto de 0, ou seja σ ≈ 0,5, longe de logit(0,1) = −2,197.

**[INFERÊNCIA]** Com o Adam, cada passo move um parâmetro em cerca de lr, então após 80 passos o viés cai no máximo cerca de 0,16. As saídas brutas ficam perto de 0,46, e só a normalização posterior (soma 6) traz a média para 0,1. A dispersão entre dezenas que sobra vem principalmente da projeção aleatória inicial da sequência, que é ruído. Isso é coerente com os bins de calibração publicados (médias de 0,086 e 0,114, e bins acima de 0,2) e com os piores Brier da tabela. Além disso, `torch.manual_seed(seed)` em cada retreino reinicia sempre os mesmos pesos iniciais. **[NÃO VERIFICÁVEL]** sem PyTorch e sem as previsões individuais. **[PROPOSTA]** Inicializar o viés da cabeça em logit(0,1) e os pesos da cabeça em zero, para que o modelo parta do uniforme. Usar parada antecipada com validação temporal interna, decaimento de peso e um número de passos fixado por orçamento.

## 7.6 Outros modelos

- **Logística** (C=1, L2): é a de menor dispersão (RMS de 0,0053), por isso a de menor perda. Regularização forte em relação ao sinal.
- **Random forest** (60 árvores, profundidade 6, folha mínima 20): inclinação negativa (−0,014), ou seja, o que aprende é ruído puro.
- **XGBoost:** a configuração é razoável (base_score estimado, 60 árvores, lr 0,05). **[NÃO VERIFICÁVEL]** aqui. A verificação do dispositivo de treino (ml.py:98–101) é boa prática.
- **Ensemble:** a média reduz a variância e por isso perde pouco. Não cria sinal.
- **Isolation Forest:** é descritivo e ajustado após observar cada alvo, rotulado corretamente como "não previsão". **[REPRODUZIDO]** `anomaly --start 21 --end 3097 --train-window 500 --seed 42` gerou 3.077 escores, e o top 5 (2900, 1300, 2052, 2508, 25) é idêntico ao publicado até a última casa.

## 7.7 Uso de CPU e GPU e comparabilidade

**[FATO]** `cpu_gpu_ml.csv` mostra diferenças de Brier da ordem de 10⁻¹⁰ entre CPU e CUDA, sem efeito científico. O documento corretamente não chama de speedup a comparação "242 s misto contra 74 s CPU". **[FATO]** `docs/ML.md:20` ainda diz "GPU training is not supported in this milestone", o que contradiz `--device cuda` e a PR #15 (AUD-05).

---

# 8. Auditoria da otimização combinatória

## 8.1 Formulação e implementação — [FATO]

- O objetivo é F(S) = Σₖ wₖ·|Cₖ(S)|, a cobertura ponderada de k-subconjuntos distintos (optimization.py:39–51). Há uma heurística aleatória sobre o mesmo conjunto de candidatos, guloso por ganho marginal, genético com elitismo, recozimento simulado (temperatura geométrica a partir do guloso), busca exata limitada e MILP (HiGHS via SciPy).
- MILP (optimization.py:97–127): variáveis binárias xᵢ e y_s, com Σxᵢ = m e y_s ≤ Σ_{i: s⊂Tᵢ} xᵢ, maximizando Σ w·y_s. É a formulação padrão de cobertura máxima e está correta. O status, o limite dual e o gap são relatados corretamente. **[PROPOSTA]** As variáveis y_s podem ser contínuas em [0,1] sem perda, porque no ótimo assumem valores inteiros, o que reduz a ramificação (AUD-37).
- **[REPRODUZIDO]** Os objetivos de U8, U12 e U60 coincidem exatamente com `optimization.csv` (heurísticas determinísticas, 500 iterações, seed 42).

## 8.2 As funções objetivo correspondem aos objetivos probabilísticos? (AUD-10)

**Não diretamente. [FATO]** A cobertura é uma *proxy*. Probabilidades exatas calculadas pelo próprio código (`exact_events`), conferidas com o enumerador do auditor:

| Carteira | Objetivo de cobertura | Sorteios com ≥4 acertos em algum jogo | Diferença contra empacotamento em U60 |
| --- | --- | --- | --- |
| U60, guloso, genético, recozimento ou MILP (10 jogos) | 760 (limite atingido) | 217.900 | 0 (máximo teórico) |
| U60, aleatório (10 jogos) | 756 | 217.756 | −0,07% |
| U12, genético (10 jogos) | 619 | 201.924 | **−7,3%** |
| U12, guloso ou recozimento | 598 | 199.451 | −8,5% |
| U12, aleatório | 514 | 174.856 | −19,8% |
| U8, guloso, genético, recozimento ou exato (3 jogos) | 184 | 58.632 | **−10,3%** contra 65.370 |

**[INFERÊNCIA]** Dentro de um universo fixo, maior cobertura acompanha maior P(≥4). Mas restringir o universo (o "desdobramento") **reduz** a probabilidade incondicional de premiação: a garantia só vale **condicionada** a k dezenas sorteadas caírem em U, como `OPTIMIZATION.md` corretamente diz. A frase "Ganho sobre uniforme 21,79%" (README da campanha, linha 128) refere-se ao objetivo de cobertura, não à probabilidade. O ganho de P(≥4) do genético sobre o aleatório em U12 é de 15,5%, e qualquer empacotamento em U60 supera ambos.

## 8.3 Otimização direta dos objetivos solicitados — [FATO]/[PROPOSTA]

| Objetivo | Solução |
| --- | --- |
| P(pelo menos uma quadra+) | Empacotamento com interseções ≤ 1 (§5.3): ótimo m·21.790/C(60,6) até m ≈ 100 |
| P(pelo menos uma quina+) | Qualquer carteira com interseções ≤ 3: m·325/C(60,6) |
| P(sena) | m/C(60,6) para quaisquer jogos distintos; não otimizável |
| Cobertura de subconjuntos | Problema de cobertura máxima, NP-difícil em geral; o MILP atual serve |
| Diversidade e redundância | Hamming e Jaccard já calculados; para m pequeno o ótimo é trivial em U60 |
| Variância dos resultados | Com prêmios fixos, Var(prêmio total) cresce com as sobreposições; o empacotamento minimiza covariâncias positivas entre jogos |
| Valor esperado | Invariante à carteira com prêmios fixos (§5.4); só o compartilhamento parimutuel pode mudá-lo, e isso exige dados de popularidade inexistentes |

## 8.4 Cobertura não é previsão — [FATO]

Sob H0, nenhuma carteira altera a distribuição do sorteio. A cobertura redistribui a probabilidade entre "nenhum prêmio" e "prêmios simultâneos". O projeto deixa isso claro (OPTIMIZATION.md, PORTFOLIO.md). Recomenda-se substituir os pesos arbitrários (1,2,1,1) por objetivos probabilísticos explícitos (AUD-10).

---

# 9. Auditoria de processamento de alto desempenho

## 9.1 Correção e equivalência semântica — [FATO]/[REPRODUZIDO]

- **RNG:** baseado em contador. O estado inicial de cada índice é mix64(seed ⊕ mix64(índice)), e o fluxo é SplitMix64 (kernel.h:12–20). O mix64 é bijetivo, então estados iniciais distintos são garantidos. A probabilidade de sobreposição entre fluxos curtos (cerca de 7 passos) é desprezível: cerca de 15/2⁶⁴ por par, o que dá cerca de 4×10⁻³ sobreposições esperadas em 10⁸ índices.
- **Inteiros sem viés:** `bounded` rejeita r < 2⁶⁴ mod 60 = 16 e depois usa r mod 60 (kernel.h:21–26), o que é correto. A rejeição de duplicatas dá amostragem uniforme sem reposição.
- **Equivalência Python/C:** os mesmos passos e a mesma ordem de rejeição. `test_native_cpu` compara Python, C, C++ e OpenMP com seed 2⁶⁴−1.
- **Reproduções:**

| Experimento | Resultado | Situação |
| --- | --- | --- |
| Enumeração completa, C, C++ e OpenMP | 25827165, 18975060, 4743765, 496080, 21465, 324, 1 | idêntico à teoria e ao publicado |
| 100 M simulações, seed 42, C e OpenMP | 51579088, 37910992, 9474701, 991677, 42902, 639, 1 | idêntico ao publicado; aderência χ²₆ = 5,26, p = 0,51 |
| Python `simulate` 1M, seed 42, 2 workers | 515513, 379547, 94620, 9849, 463, 8, 0 | idêntico; aderência χ²₅ = 4,65, p = 0,46 |

## 9.2 Concorrência, overflow, memória e portabilidade — [FATO]

- O código compila sem avisos com `-O3 -std=c11 -Wall -Wextra -Werror -Wconversion -Wshadow -Wpedantic` (C e C++).
- **ASan e UBSan:** limpos (simulação, enumeração, seed 2⁶⁴−1). As entradas inválidas (0, maior que 10¹², enumeração maior que C(60,6), seed negativa, overflow de uint64, modo inválido, "1e3", ausência de argumentos) terminam todas com código 2.
- **ThreadSanitizer:** relata uma corrida em cpu.c:26 (redução em `omp critical`). **[INFERÊNCIA]** É falso positivo conhecido, porque a libgomp do GCC não é instrumentada para o TSan e a sincronização do `critical` fica invisível. Por inspeção, os histogramas locais são privados e a soma está protegida. **[PROPOSTA]** Usar `reduction(+:hist[:7])` (OpenMP 4.5), que é mais idiomático e verificável (AUD-27).
- **Overflow:** contadores uint64 e índices até 10¹² cabem. O CUDA usa `unsigned long long`. `parse_u64` rejeita entradas fora da faixa via `errno`.
- **Memória:** 7 contadores. Não há arrays grandes.
- **Portabilidade:** sem `-march=native` no Makefile, os binários rodam em CPUs antigas como o Xeon 5160. **[FATO]** `CC ?= gcc` não tem efeito, porque o make já predefine `CC=cc` (AUD-26).
- **CUDA (cuda.cu, inspeção):** histograma em memória compartilhada com `atomicAdd` a cada amostra (linha 12). A contenção em 7 contadores por 256 threads é alta. **[PROPOSTA]** Usar contadores em registradores por thread e redução por bloco (AUD-28). O tempo medido inclui kernel, sincronização e cópia, mas não a inicialização do contexto, o que está documentado. **[NÃO VERIFICÁVEL]** Não foi executado (sem GPU).
- **MPI (mpi.c, inspeção):** partição contígua, `MPI_Reduce` e tempo máximo entre ranks estão corretos. **[NÃO VERIFICÁVEL]** Não foi compilado (sem MPI aqui). A CI compila e testa com ranks locais. Nunca houve execução multinó física.

## 9.3 Metodologia de benchmark (AUD-12, AUD-13)

**[FATO]** Medições neste ambiente (2 vCPUs, medianas aproximadas):

| Binário | Enumeração completa |
| --- | --- |
| `c` (serial) | 6,26 a 6,55 s |
| `openmp` com 1 thread | 3,92 a 4,78 s |
| `openmp` com 2 threads | 2,08 a 2,98 s |

O executável OpenMP com **uma** thread é cerca de 35% mais rápido que o serial, porque o GCC gera código diferente para a função extraída pelo OpenMP; o `-fopt-info` mostra otimizações diferentes. **[INFERÊNCIA]** Isso explica o speedup **superlinear** de 2,56× com 2 workers publicado para o MyHoneyBee (5,294 s contra 2,064 s) e invalida a leitura de "C contra OpenMP" como eficiência paralela. O projeto já calcula `parallel_speedup` com o mesmo binário (hpc.py:125–136), o que está correto, mas as tabelas `hpc.csv` e o README misturam as duas noções.

**[FATO]** Na tabela OpenMP do README (linhas 165–171), a coluna "Speedup" usa uma linha de base de 1 worker medida em cada execução (de 1,753 a 1,846 s, implícito), não os 1,787 s mostrados na linha "1". Por exemplo, 1,787/0,974 = 1,835, e não 1,800. O leitor não consegue rederivar a coluna.

**Tempo computacional e tempo total. [FATO]** O projeto separa os dois corretamente. Para o CUDA com 1M, o tempo computacional é 0,0020 s e o total 0,192 s, dominado pela inicialização do contexto.

**As 100 M simulações sustentam as conclusões? [INFERÊNCIA]** Sim, para o que afirmam: o kernel e o RNG reproduzem a distribuição exata (p = 0,51) e o histograma é idêntico entre backends. Elas não dizem nada sobre a loteria real, o que o projeto também reconhece.

**Afinidade, NUMA e topologia. [FATO]** O projeto não fixa afinidade (só a relata). O i7-12650H é híbrido (6 núcleos P e 4 núcleos E, 16 threads) e roda sob WSL2, e o Stargate master tem 2 soquetes de Xeon 5160. A eficiência de 35,9% com 16 workers mede threads lógicas, não núcleos físicos.

## 9.4 Benchmarks adicionais propostos — [PROPOSTA]

1. Escalabilidade forte e fraca com o **mesmo** binário, `OMP_PROC_BIND=close/spread` e `OMP_PLACES=cores`, separando núcleos P e E (taskset) e com intervalos de confiança (bootstrap das repetições, n ≥ 10).
2. MPI em 1, 2 e 4 nós × 1, 2 e 4 ranks no Stargate, com `srun --cpu-bind=cores`, medindo comunicação (o Reduce de 7 uint64 é desprezível) e o tempo de inicialização separado (`MPI_Init` até a barreira).
3. Híbrido MPI+OpenMP, com balanceamento `schedule(dynamic,chunk)` para a enumeração, cujo custo depende do maior elemento.
4. CUDA: variar blocos e threads, histogramas em registradores e medir em separado o contexto (`cudaFree(0)`), a alocação e o kernel com `cudaEvent`.
5. Teste estatístico do RNG por índice com bateria externa (PractRand ou TestU01 SmallCrush) sobre o fluxo concatenado.
6. Registrar `lscpu`, a versão do compilador, as flags, o governador de frequência e a temperatura, com 3 a 5 repetições de aquecimento descartadas.

---

# 10. Auditoria dos dados e das evidências

## 10.1 Integridade, autenticidade e completude — [FATO]

| Verificação | Resultado |
| --- | --- |
| Fonte terceira 1: `lobistatv/trunfo-lotofacil-dados` (`megasena.json`, atualizado em 11/12/2026 01:35, 3.097 concursos) | `dataset_sha256` normalizado no formato do projeto = **d963a69dad2c264ba30625b3aa042bb5522d06dfe1e71b8ad3f55dc0a225163a**, idêntico ao manifesto |
| Fonte terceira 2: `guilhermeasn/loteria.json` (concursos 1–2797, sem datas) | 0 divergências de dezenas |
| Fonte terceira 3: `neliobnjr/megasena` (2.773 registros) | 0 divergências de dezenas; 1 data divergente (concurso 1754: 2015-10-04 nessa fonte contra 2015-10-24 na base, provável erro da fonte terceira, pois 04/10/2015 foi domingo) |
| Continuidade | concursos 1…3097 sem lacunas; datas estritamente crescentes; intervalos de 1 a 15 dias |
| `audit-db` do projeto sobre a base reconstruída | integridade ok, 3.097 revisões, digest idêntico |

**[INFERÊNCIA]** A base congelada é idêntica, após normalização, a uma compilação pública independente, e consistente com duas outras. **[NÃO VERIFICÁVEL]** A autenticidade contra a fonte primária da CAIXA (API e XLSX oficiais) não pôde ser verificada, porque a rede do ambiente é restrita e as fontes terceiras podem compartilhar uma origem comum. O próprio projeto marca esse gate (G04) como pendente.

## 10.2 Evidências presentes e apenas referenciadas — [FATO]

| Evidência | Presente no repositório? | Verificável aqui? |
| --- | --- | --- |
| 16 CSV, 9 SVG, 3 MD, `evidence-manifest.json` | Sim | Sim: conferidos |
| 3 ZIPs (`rodada-completa-…`, `validacao-pr14-…`, `rodada-avancada-…`) e 102 hashes internos | **Não** (`evidence/` contém só README) | **[NÃO VERIFICÁVEL]** |
| JSON completos de ML (60 MB e 28 MB, com previsões individuais) | Não | **[NÃO VERIFICÁVEL]** |
| Backups SQLite (`sqlite_sha256 46a8307b…`) | Não (por desenho) | **[NÃO VERIFICÁVEL]** |
| Logs, `packages.txt`, ambiente | Não | **[NÃO VERIFICÁVEL]** |

O verificador `scripts/verify-experiment-evidence.py` foi revisado: verifica o SHA-256 do arquivo, o CRC do ZIP, duplicatas, caminhos inseguros, entradas não listadas e os hashes internos, e não extrai nada. Está correto, mas não pôde ser executado sem os ZIPs.

## 10.3 Correspondência entre gráficos e resultados — [FATO]

- `frequencies.svg`: as 60 barras têm altura de exatamente 0,7×contagem (razão mínima e máxima de 0,7).
- `ml-brier.svg` e `ml-logloss.svg`: as 9 posições dos círculos convertidas para a escala coincidem com os deltas do `ml.csv` com 1 casa decimal (×10⁻⁶).
- `hpc-wall.svg`, `openmp.svg`, `optimization-12.svg`, `anomaly.svg` e `patterns.svg`: os rótulos coincidem com os CSV.
- Nenhum SVG contém `<script>`, `foreignObject` ou `href` externo.

## 10.4 Afirmações documentais não sustentadas ou imprecisas

| Afirmação | Situação |
| --- | --- |
| "interseções consecutivas e lag-1 não rejeitam" (README da campanha, linha 34) | Verdadeira para o protocolo RC1, mas sensível ao agrupamento (AUD-02) |
| "Ganho sobre uniforme 21,79%" (linha 128) | Ganho de cobertura, não de probabilidade (AUD-10) |
| "não é … prova de ótimo global para seis jogos" (PORTFOLIO.md:3) | Subestima: a carteira é ótima para P(≥4), P(≥5), P(6) e para a cobertura com m = 6 (AUD-11) |
| "GPU training is not supported" (ML.md:20) | Desatualizada (AUD-05) |
| "mergeable=false" para #11 e #12 (INTEGRATION-AUDIT:12–13) | Não confirmada (AUD-06) |
| "causa exata não confirmada" do SIGILL (REPRODUCIBILITY.md:17) | Explicação provável disponível (AUD-25) |
| "CUDA validado fisicamente", "11/11 testes ML", "76/77 testes" | **[NÃO VERIFICÁVEL]**: dependem dos ZIPs ausentes |
| "Resultado preliminar … Holm 0,045; … 0,0108" (linha 34) | **[NÃO VERIFICÁVEL]**: execuções não publicadas |

## 10.5 Revisões de concursos e coerência de datas

Não houve divergência de dezenas entre as fontes. A tabela `revisions` não pôde ser auditada (a base do autor não está no repositório). O único evento extremo identificado, a repetição de 5 dezenas entre os concursos 308 e 309, merece conferência contra o registro oficial (AUD-23).

---

# 11. Auditoria do dashboard

**Teste dinâmico. [FATO]** O servidor foi executado em porta local isolada sobre a base reconstruída.

| Grupo | Resultado |
| --- | --- |
| 17 rotas funcionais (`/`, `/history` com filtro e página, `/statistics`, `/matrix?mode=phi`, `/reports`, `/report`, exportações JSON e CSV, `/campaigns` com seções e ordenação, figura, dados, manifesto, `/healthz`) | todas 200 |
| Latência típica | cerca de 60 ms (recarrega e valida a base inteira em cada requisição); `/campaigns` cerca de 2 ms |
| Separação histórico e atual | `/campaigns` lê só CSV versionados e avisa que "não recalcula sobre o banco local"; `/history` mostra a base local, rotulada como "pode ser mais recente". **Separação clara.** |
| Dados ausentes | página de erro 503/400 sem dados fictícios (`test_missing_db`) |
| Arquivos grandes | limite de 24 MiB para relatórios e 512 KiB para recursos da campanha; os JSON de ML de 60 MB são substituídos por CSV compactos |
| Temas | auto, claro e escuro por links; `color-scheme` e `prefers-color-scheme` |
| Responsividade | grade adaptativa, tabelas com rolagem horizontal, media query de 560 px |
| Acessibilidade (inspeção) | `lang="pt-BR"`, `aria-label` na navegação, `scope` em cabeçalhos de tabela, `alt` nas figuras, valores numéricos impressos junto às cores; **faltam** link para pular ao conteúdo, foco visível customizado, `<caption>` nas tabelas e texto alternativo detalhado para os gráficos; a matriz 60×60 é difícil de ler por leitor de tela |
| Métodos HTTP | GET; POST → 405; HEAD e OPTIONS → 501 (o HEAD não implementado pode afetar verificadores de saúde) |
| Exportação | CSV do histórico, JSON original e CSV e manifesto da campanha, com `Content-Disposition` seguro |

A segurança do dashboard está no §12.1.

---

# 12. Auditoria de segurança

## 12.1 Dashboard — [FATO] (18 sondas)

| Vetor | Sonda | Resultado |
| --- | --- | --- |
| Path traversal | `name=../../../../etc/passwd`, codificado `..%2F`, `campaign=../..`, `name=../../README.md` | 404 em todos (regex e allowlist) |
| Symlink | `evil.json → /etc/passwd` no diretório de relatórios | 404 (`is_symlink`, `O_NOFOLLOW`, `S_ISREG`) |
| XSS refletido | `<script>` em `number`, `<img>` em `section`, `<b>` em `model`, caminho `/%3Cscript%3E` | 400/404, sem reflexo bruto; saída com `html.escape` |
| Injeção de cabeçalho | `%0d%0aSet-Cookie`, `%0d%0aX-Injected` em nomes de arquivo | 404; nenhum cabeçalho injetado |
| DNS rebinding | `Host: attacker.example`, `Host: 127.0.0.1.nip.io` | 403 |
| Limites | 13 parâmetros de consulta → 400; URL com mais de 2048 caracteres → 414 | ok |
| Cabeçalhos | CSP `default-src 'none'; style-src 'unsafe-inline'; img-src 'self'; form-action 'self'; frame-ancestors 'none'; base-uri 'none'`, `nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: no-referrer`, `Cache-Control: no-store` | adequados; o SVG também recebe CSP |
| Exposição | cabeçalho `Server: BaseHTTP/0.6 Python/3.13.18` | divulga versão (baixo) |
| Disponibilidade | uma conexão incompleta bloqueia **todas** as requisições por 10 s (servidor monothread, `settimeout(10)`, web.py:84–89) | DoS local trivial (AUD-14) |

## 12.2 Integração futura com Cloudflare Access (AUD-15) — [PROPOSTA]

A allowlist de Host é fixa em `127.0.0.1` e `localhost` (web.py:26), então qualquer túnel ou proxy com nome público receberá 403. Requisitos mínimos antes de publicar:

1. Allowlist de Host configurável e explícita.
2. Validação criptográfica do `Cf-Access-Jwt-Assertion` (assinatura contra o JWKS da equipe, `aud` e `exp`), sem confiar em cabeçalhos de identidade não assinados.
3. Servidor de produção (threads ou ASGI) atrás do `cloudflared`, mantendo o bind em loopback.
4. Limite de taxa e de conexões.
5. Remover o cabeçalho de versão.
6. Registro de acesso.

## 12.3 Ingestão e dados — [FATO]

- O XLSX é aberto com defusedxml obrigatório, `read_only`, `data_only`, `keep_links=False`, com limite de 25 MiB compactado e 100 MiB descompactado. **[FATO]** O limite descompactado usa o `file_size` declarado no diretório central do ZIP (bulk.py:88), que um arquivo malicioso pode falsear (AUD-36, baixo).
- A API usa URL fixa HTTPS, resposta limitada a 2 MB, inteiros estritos, rejeição de concurso regressivo e `BEGIN IMMEDIATE` antes de checar conflitos.
- O SQLite usa somente consultas parametrizadas; leitura com `mode=ro` e `query_only`.
- Não há desserialização de pickle; o projeto não persiste modelos.
- Os subprocessos rodam sem shell e com argumentos em lista. Os alertas S603/S607 do ruff são falsos positivos.

## 12.4 Cadeia de suprimentos (AUD-16) — [FATO]

As actions estão fixadas por SHA, o que é bom. Os requisitos Python são só faixas, sem `--require-hashes` nem lockfile, e o `pip install ruff` na CI não está fixado. Não há CodeQL nem varredura de segredos configurada no repositório (as configurações do GitHub são **[NÃO VERIFICÁVEL]**).

## 12.5 Segredos e privacidade — [FATO]

A varredura do histórico Git inteiro, incluindo todos os refs de PR, não encontrou token, chave, senha nem chave privada (a única ocorrência é texto da GPL). Os documentos públicos expõem o nome de usuário local "spero" (`/mnt/c/Users/spero/Downloads`, REPRODUCIBILITY.md:107 e 109), de baixo risco (AUD-33). Os JSON da CLI incluem `platform.platform()` e versões de pacotes, e o projeto já alerta para revisar antes de publicar.

---

# 13. Auditoria de engenharia de software

## 13.1 Arquitetura, modularidade e acoplamento — [FATO]

A arquitetura em módulos coesos por domínio está correta: data e bulk (ingestão), analysis e inference (estatística), evaluation (backtest), ml e ml_deep, optimization, hpc com núcleo nativo compartilhado, pipeline e ops (operação), web, dashboard e campaigns (interface) e acceptance (aceite). A dependência é unidirecional, sem ciclos (pipeline → data e evaluation; provenance → pipeline). O núcleo é só biblioteca padrão, com dependências opcionais carregadas tarde e mensagens claras.

## 13.2 Legibilidade, comentários, tipagem e complexidade — [FATO]

- O estilo é extremamente denso: várias instruções por linha com `;`, nomes curtos e quase nenhuma docstring. Isso dificulta revisão e manutenção.
- Não há anotações de tipo, então o mypy não verifica nada útil.
- Há funções longas: `__main__.main` (165 instruções, 22 ramos), `web.do_GET` (62 instruções, 22 ramos), `campaigns.view` (73), `pipeline.pipeline` (67), `ml.evaluate_ml` (19 ramos) e `evaluation.evaluate` (19 ramos).
- A configuração do ruff tem só E9, F63, F7 e F82. Uma varredura ampla encontrou 56 itens, entre eles 10 F401 (imports não usados) e 1 F841 (AUD-17).

## 13.3 Tratamento de exceções — [FATO]

A CLI captura `KeyError` e `TypeError` junto com os erros esperados e imprime "Erro: …" sem traceback (`__main__.py:157`), o que mascara erros de programação (AUD-18). O `ops.backup` tem um bloco `except` sem efeito (AUD-19). O web captura amplamente e devolve páginas genéricas, o que é aceitável para a interface.

## 13.4 Duplicação e código morto — [FATO]

- A estatística de Pearson está implementada duas vezes (`analysis.statistic` e `inference.metrics`).
- Há dois simuladores com protocolos distintos (`analysis.simulate` com sha256 por bloco e `hpc.python_run` com SplitMix), separação documentada.
- Constantes da campanha estão fixas em `campaigns.py` (109–114, 168–170): 130.740, 1.950, 6 e "Holm 0,01032". Isso traz risco de divergência dos CSV (AUD-20).

## 13.5 CLI e documentação — [FATO]

Os comandos documentados existem e as opções conferem. Inconsistências: ADMIN.md:6 aponta para branch obsoleta (AUD-04); ML.md:20 está desatualizado (AUD-05); STARGATE.md:14 recomenda tmux, enquanto REPRODUCIBILITY recomenda nohup; o lock do cron em STARGATE.md:23 (`data/sync.lock`) difere do `daily.sh` (`data/.daily.lock`), o que permite coletores simultâneos (AUD-24); a documentação mistura português e inglês.

## 13.6 Testes — [FATO]

São 79 testes no total. A cobertura de linhas em processo (stdlib `trace`) vai de 80% a 100% por módulo. Testes frágeis ou fracos: `test_infer` verifica só determinismo e tamanhos; não há teste de calibração dos valores-p sob H0 (tamanho do teste), nem valores de referência numéricos independentes para as estatísticas, nem testes de fronteira para `normalize` com probabilidades extremas ou janelas mínimas em `evaluate_ml` (AUD-32). Não foram observados falsos positivos: todos os testes falham quando a propriedade testada é violada.

## 13.7 Compatibilidade com processadores antigos (AUD-25) — [FATO]/[INFERÊNCIA]

A partir da versão 2.4, as rodas do NumPy exigem x86-64-v2 (SSE4.1, SSE4.2, POPCNT e outras extensões). O Xeon 5160 (Woodcrest, 2006) não tem SSE4.1, SSE4.2 nem POPCNT. **[INFERÊNCIA]** Isso explica o SIGILL relatado. Para confirmar: `grep -o -w 'sse4_1\|sse4_2\|popcnt' /proc/cpuinfo | sort -u` no Stargate, que não deve listar nada. O `install.sh` já sonda cada import em processo separado, o que é boa prática. Alternativas: NumPy < 2.4 num ambiente dedicado, ou compilar com `-Dcpu-baseline=none`.

## 13.8 Autoria, licença e citação — [FATO]

- Todos os commits de autoria humana em todos os refs (29) são de "Sperotto <sperotto.lucas@outlook.com>"; os demais (6) são do Dependabot ou merges de teste do GitHub. CITATION.cff, pyproject e README atribuem a autoria a Lucas Kriesel Sperotto.
- O `LICENSE` tem o texto da GPLv3 (35.149 bytes, 674 linhas) e a SPDX GPL-3.0-only é usada de forma consistente.
- As dependências são compatíveis com GPLv3: openpyxl (MIT), defusedxml (PSF), NumPy, SciPy, scikit-learn e PyTorch (BSD), XGBoost e PyArrow (Apache-2.0).
- O CITATION.cff é válido no formato 1.2.0, mas não tem `date-released`, `commit` nem DOI (AUD-35).
- A tabela `license = {text=…}` no pyproject está obsoleta frente à PEP 639 (AUD-34).

---

# 14. Resultados dos testes executados

O detalhamento está em `RESULTADOS_DOS_TESTES.md`. Resumo:

| Bateria | Resultado |
| --- | --- |
| `python -m unittest discover -s tests` (Python 3.13.18, sem nativos) | 79 testes, OK, 7 pulados (PyArrow, CUDA ×2, MPI, nativos, PyTorch, XGBoost), 11,8 s |
| `make -C hpc cpu` com flags estritas e depois `test_hpc.py` | build limpo; 7 testes, OK, 2 pulados (CUDA, MPI) |
| ruff (configuração do projeto) | sem achados |
| ruff (conjunto amplo F, B, S, UP, SIM, PL) | 56 achados, nenhum erro funcional |
| ASan e UBSan (nativo) | limpo |
| ThreadSanitizer (OpenMP) | 2 avisos, falso positivo da libgomp |
| Validação de entradas do binário nativo | 8 de 8 rejeitadas com código 2 |
| Dashboard: 17 rotas e 18 ataques | 17 de 17 com 200; 18 de 18 bloqueados |
| Reproduções científicas | todos os itens da tabela do §1.2 idênticos ou estatisticamente compatíveis |
| Cobertura (`trace`, em processo) | de 80% (ops, ml) a 100% (acceptance) |

---

# 15. Lista de inconsistências e problemas

Escalas usadas. **Gravidade:** crítica, alta, média, baixa ou informativa. **Prioridade:** P1 (antes de qualquer release estável ou da fase prospectiva), P2 (próxima versão), P3 (planejado), P4 (oportunidade). **Nenhum item foi classificado como crítico:** não se encontrou erro que invalide resultado publicado nem vulnerabilidade explorável remotamente na configuração documentada.

---

### AUD-01 — PR #13 com especificador de versão inválido
- **Gravidade:** média (risco somente se for integrada). **Prioridade:** P1. **Etiqueta:** [FATO]
- **Arquivo e linha:** `requirements-deep.txt:2` na branch `dependabot/pip/torch-gte-2.15.0cpu-and-lt-3` (commit ddba032).
- **Evidência:** `packaging.requirements.Requirement("torch>=2.15.0+cpu,<3")` lança `InvalidRequirement: Local version label can only be used with == or != operators` (packaging 26.3, pip 26.2.1).
- **Consequência:** quebra `pip install -r requirements-deep.txt`, o job `ml-deep` da CI e o perfil `full` de `install.sh`.
- **Reprodução:** `python -c "from packaging.requirements import Requirement as R; R('torch>=2.15.0+cpu,<3')"`.
- **Correção proposta:** fechar a PR. Se desejado, usar `torch>=2.15,<3` e fixar a versão validada num lockfile.
- **Teste necessário:** job de CI que valide todos os `requirements*.txt` com `pip install --dry-run` ou `packaging`.

### AUD-02 — Conclusão do teste de interseções depende do agrupamento 4+
- **Gravidade:** alta (científica). **Prioridade:** P1. **Etiqueta:** [FATO] + [INFERÊNCIA]
- **Arquivo e linha:** `megasena/inference.py:48–50`; `docs/METHODOLOGY.md:38`; `docs/experiments/2026-12-11-12/README.md:34`.
- **Evidência:** Monte Carlo independente (10⁶ réplicas, xoshiro256**). Versão agrupada: estatística 7,6387, p = 0,1033. Versão 0–6 (anterior à RC1): estatística 55,33, p = 0,0025, Holm cerca de 0,0074. A diferença vem de um único par de concursos com 5 dezenas comuns (308/309), com esperado de 0,0201.
- **Consequência:** "interseções consecutivas não rejeitam" depende de uma escolha feita depois de análises anteriores da mesma base. O leitor não é informado da sensibilidade.
- **Reprodução:** `scripts_auditoria/mc_global.c` (saída `results/mc_global_1e6.txt`).
- **Correção proposta:** relatar as duas versões e registrar a cronologia da decisão. Tratar o evento de 5 repetições como hipótese exploratória. Pré-especificar, para dados futuros, um teste dedicado a repetições extremas (por exemplo, a contagem de pares com 4 ou mais interseções contra Poisson).
- **Teste necessário:** teste de regressão com histórico sintético contendo uma repetição de 5 dezenas, verificando que as duas estatísticas são calculadas e publicadas.

### AUD-03 — Não estacionariedade da evidência de não uniformidade
- **Gravidade:** média. **Prioridade:** P2. **Etiqueta:** [FATO] + [INFERÊNCIA] (exploratório)
- **Arquivo e linha:** `docs/experiments/2026-12-11-12/README.md:49–56`; `megasena/inference.py:57–79` (não há análise temporal).
- **Evidência:** primeira metade p = 0,32; segunda metade p = 7,5×10⁻⁵; dezena 10 com homogeneidade entre terços de p = 0,008; varredura de ponto de mudança com permutação p ≈ 0,051, máximo no concurso 1751.
- **Consequência:** estimativas de "viés" baseadas no histórico completo misturam regimes, e a premissa de estacionariedade dos modelos e do protocolo prospectivo fica fragilizada.
- **Reprodução:** `scripts_auditoria/stats_independent.py` e `predictive_tests.py`.
- **Correção proposta:** incluir análise temporal pré-especificada (CUSUM ou varredura com permutação, janelas fixas definidas antes de olhar os dados) e relatar a heterogeneidade. Não inferir causas físicas.
- **Teste necessário:** teste que gere sorteios com mudança de regime conhecida e verifique o poder da varredura, e outro que verifique o tamanho de 5% sob H0.

### AUD-04 — ADMIN.md manda instalar branch obsoleta com bug conhecido
- **Gravidade:** média (operacional). **Prioridade:** P1. **Etiqueta:** [FATO] reproduzido
- **Arquivo e linha:** `docs/ADMIN.md:6` (`git clone --branch feat/scientific-lab-v1.0`).
- **Evidência:** naquela branch (cd2ed2f), `python -m megasena generate …` termina com `UnboundLocalError: cannot access local variable 'TOTAL'` (`__main__.py:104` faz `from .hpc import benchmark,TOTAL` dentro da função).
- **Consequência:** administradores que seguirem o manual instalam a candidata anterior às correções das PRs #14–#17.
- **Reprodução:** `git archive origin/feat/scientific-lab-v1.0 | tar -x -C v10 && cd v10 && python3 -m megasena --db BASE generate --games 3`.
- **Correção proposta:** apontar para `main` num commit ou tag aceitos.
- **Teste necessário:** verificação de documentação (script que extraia comandos `git clone --branch` dos `.md` e confira que a branch é `main` ou uma tag).

### AUD-05 — ML.md afirma que GPU não é suportada
- **Gravidade:** baixa. **Prioridade:** P2. **Etiqueta:** [FATO]
- **Arquivo e linha:** `docs/ML.md:20`.
- **Evidência:** a CLI tem `--device cpu|cuda|auto` (`__main__.py:70`), e a PR #15 e a campanha usam CUDA.
- **Consequência:** documentação contraditória sobre um recurso central.
- **Reprodução:** leitura.
- **Correção proposta:** atualizar a seção, explicando o padrão em CPU, o CUDA explícito sem fallback e o determinismo.
- **Teste necessário:** não se aplica (revisão de documentação).

### AUD-06 — "mergeable=false" das PRs #11 e #12 não se confirma
- **Gravidade:** baixa. **Prioridade:** P3. **Etiqueta:** [FATO] + [INFERÊNCIA]
- **Arquivo e linha:** `docs/INTEGRATION-AUDIT-20261212.md:12–13`.
- **Evidência:** `git merge-tree --write-tree origin/main pr/11` e `pr/12` terminam sem conflito, e o GitHub gerou `refs/pull/{11,12}/merge` às 15:32 UTC.
- **Consequência:** sugere conflito que não existe.
- **Reprodução:** os comandos acima após `git fetch origin '+refs/pull/*/head:refs/remotes/pr/*'`.
- **Correção proposta:** registrar "mergeable desconhecido (cálculo assíncrono)" ou consultar novamente. Rebasear com `@dependabot rebase` e integrar após CI verde.
- **Teste necessário:** CI verde nas PRs rebaseadas.

### AUD-07 — Calibração com bins fixos de 0,1 é pouco informativa
- **Gravidade:** média. **Prioridade:** P2. **Etiqueta:** [FATO]
- **Arquivo e linha:** `megasena/ml.py:116–128`.
- **Evidência:** `calibration.csv` mostra 2 a 5 bins por modelo, quase toda a massa em [0;0,1) e [0,1;0,2). As inclinações individuais C/A reconstruídas vão de −0,014 a 0,107.
- **Consequência:** o excesso de confiança (cerca de 10 vezes) não aparece como métrica.
- **Reprodução:** `scripts_auditoria/ml_decompose.py` sobre a saída reproduzida.
- **Correção proposta:** bins por quantis, inclinação e intercepto de recalibração, diagrama de confiabilidade com IC e teste por martingal.
- **Teste necessário:** com previsões sintéticas de inclinação conhecida (por exemplo 0,5), o estimador deve recuperar a inclinação.

### AUD-08 — Subtreino provável dos modelos profundos
- **Gravidade:** média. **Prioridade:** P2. **Etiqueta:** [INFERÊNCIA] (não executado)
- **Arquivo e linha:** `megasena/ml_deep.py:14, 28, 37–47`; `megasena/ml.py:189`.
- **Evidência:** cerca de 80 passos de Adam (lr 0,002) por retreino com janela de 500; viés de saída iniciado perto de 0 (σ ≈ 0,5), longe de logit(0,1); a média só é corrigida pela normalização posterior; bins publicados acima de 0,2.
- **Consequência:** o desempenho inferior reflete ruído de inicialização, não "complexidade" nem sobreajuste propriamente dito.
- **Reprodução:** requer PyTorch e as previsões individuais (AUD-22).
- **Correção proposta:** inicializar a cabeça em zero e o viés em logit(0,1); validação temporal interna com parada antecipada; decaimento de peso; registrar a perda de treino e validação.
- **Teste necessário:** com dados uniformes sintéticos, as previsões sem normalização devem ter média de 0,1 ± 0,005 após o treino.

### AUD-09 — Primeiros retreinos usam 20 concursos
- **Gravidade:** baixa. **Prioridade:** P3. **Etiqueta:** [FATO]
- **Arquivo e linha:** `megasena/ml.py:151, 173–174`.
- **Evidência:** `training_trace[0]` tem alvos 21–40 para prever 41–90. O ΔBrier no período 41–540 é de 2 a 4 vezes o dos períodos seguintes (Bayes 3,9×10⁻⁴ contra 1,1×10⁻⁵ em 1541–3097).
- **Consequência:** as médias globais misturam fases de aquecimento.
- **Reprodução:** `ml_decompose.py`.
- **Correção proposta:** relatar métricas por período e começar a avaliação após um aquecimento pré-especificado (por exemplo, concurso 541).
- **Teste necessário:** testar que o relatório inclui a quebra por período.

### AUD-10 — Cobertura apresentada como ganho sem a perda de probabilidade no universo reduzido
- **Gravidade:** média. **Prioridade:** P2. **Etiqueta:** [FATO]
- **Arquivo e linha:** `docs/experiments/2026-12-11-12/README.md:128`; `docs/OPTIMIZATION.md:3`; `megasena/optimization.py:46–51`.
- **Evidência:** U12 genético com cobertura 619 dá 201.924 sorteios com ≥4, contra 217.900 de um empacotamento em U60 (−7,3%). Em U8, −10,3%. Os pesos (1,2,1,1) não derivam de nenhum objetivo probabilístico.
- **Consequência:** um leitor pode concluir que maior cobertura significa maior chance de prêmio.
- **Reprodução:** `python -m megasena optimize --numbers 1..12 --games 10 --candidates 300 --weights 1 2 1 1 --method compare --iterations 500 --seed 42 --exact-probabilities`.
- **Correção proposta:** relatar sempre P(≥4), P(≥5) e P(6) exatas ao lado da cobertura e comparar com o empacotamento ótimo em U60. Oferecer o objetivo "maximizar P(≥4)" diretamente.
- **Teste necessário:** teste do teorema de exclusividade (6 jogos com interseções ≤ 1 dão exatamente 6·21.790).

### AUD-11 — Otimalidade da carteira subestimada
- **Gravidade:** informativa. **Prioridade:** P4. **Etiqueta:** [FATO] (demonstração no §5.3)
- **Arquivo e linha:** `docs/experiments/2026-12-11-12/PORTFOLIO.md:3`.
- **Evidência:** teorema de exclusividade e enumeração completa (a distribuição de jogos premiados com ≥4 nunca passa de 1).
- **Consequência:** nenhuma; apenas precisão.
- **Reprodução:** `scripts_auditoria/portfolio_exact.c`.
- **Correção proposta:** dizer "ótima para P(≥4), P(≥5) e P(6), mas não única e sem efeito sobre o valor esperado".
- **Teste necessário:** o mesmo de AUD-10.

### AUD-12 — Speedup entre binários diferentes mistura compilação e paralelismo
- **Gravidade:** média (metodológica). **Prioridade:** P2. **Etiqueta:** [FATO]
- **Arquivo e linha:** `megasena/hpc.py:118–122` (`speedup_vs_baseline`); `docs/experiments/2026-12-11-12/README.md:132–163`; `data/hpc.csv`.
- **Evidência:** na enumeração, o OpenMP com 1 thread levou de 3,9 a 4,8 s e o C serial de 6,3 a 6,5 s; o `-fopt-info` mostra otimizações diferentes. O dado publicado do MyHoneyBee tem speedup superlinear (2,56×) com 2 workers.
- **Consequência:** quem compara as colunas "c" e "openmp" superestima a eficiência paralela.
- **Reprodução:** `OMP_NUM_THREADS=1 hpc/bin/openmp enumerate 50063860 42` contra `hpc/bin/c enumerate 50063860 42`.
- **Correção proposta:** publicar apenas o speedup paralelo com o mesmo binário. Se comparar binários, rotular como "comparação de implementações". Considerar compilar o serial como OpenMP com 1 thread.
- **Teste necessário:** benchmark de regressão que registre o binário OpenMP com 1 thread junto do serial.

### AUD-13 — Tabela OpenMP não permite rederivar o speedup
- **Gravidade:** baixa. **Prioridade:** P3. **Etiqueta:** [FATO]
- **Arquivo e linha:** `docs/experiments/2026-12-11-12/README.md:165–171`; `data/openmp.csv`.
- **Evidência:** 1,787147/0,973789 = 1,835, mas a tabela mostra 1,800. As linhas de base implícitas variam de 1,753 a 1,846 s.
- **Consequência:** a tabela parece inconsistente para quem a confere.
- **Reprodução:** aritmética.
- **Correção proposta:** incluir a coluna "base de 1 worker da execução" e o IC das repetições.
- **Teste necessário:** validar no CSV que speedup = base/tempo.

### AUD-14 — Dashboard monothread bloqueável; cabeçalho de versão; sem HEAD
- **Gravidade:** baixa (seria alta se exposto). **Prioridade:** P3. **Etiqueta:** [FATO]
- **Arquivo e linha:** `megasena/web.py:84–89` (servidor e timeout), `:82–83` (só POST tratado).
- **Evidência:** com uma conexão incompleta aberta, `/healthz` levou 10,01 s. `Server: BaseHTTP/0.6 Python/3.13.18`. HEAD e OPTIONS devolvem 501.
- **Consequência:** qualquer usuário local que alcance a porta degrada o serviço.
- **Reprodução:** abrir um socket enviando um pedido incompleto e medir outra requisição.
- **Correção proposta:** `ThreadingHTTPServer` com limite de threads, `server_version` neutro e `do_HEAD`. Para uso remoto, servidor de produção atrás de proxy.
- **Teste necessário:** teste de concorrência (requisição lenta mais requisição normal em menos de 1 s).

### AUD-15 — Allowlist de Host fixa e integração futura com Cloudflare Access
- **Gravidade:** informativa (planejamento). **Prioridade:** P3. **Etiqueta:** [FATO] + [PROPOSTA]
- **Arquivo e linha:** `megasena/web.py:26`.
- **Evidência:** `Host` diferente de 127.0.0.1 ou localhost recebe 403.
- **Consequência:** o túnel com nome público falhará. Um "remendo" apressado poderia remover a proteção.
- **Reprodução:** requisição com `Host: dashboard.exemplo`.
- **Correção proposta:** ver §12.2 (allowlist configurável e validação do JWT do Access).
- **Teste necessário:** testes com JWT válido, expirado, com `aud` errado e ausente.

### AUD-16 — Sem lockfiles; ambiente validado diferente do ambiente da CI
- **Gravidade:** média. **Prioridade:** P1 (para release estável). **Etiqueta:** [FATO]
- **Arquivo e linha:** `requirements-*.txt`; `.github/workflows/ci.yml:102` (`pip install ruff` sem versão).
- **Evidência:** faixas como `torch>=2.3,<3` e `xgboost>=2.0,<4`. A validação física usou torch 2.9.1+cu130, scikit-learn 1.10.0 e xgboost 3.4.1 (REPRODUCIBILITY.md:15).
- **Consequência:** a CI e novas instalações testam versões que nunca foram validadas. A reprodução dos resultados não é garantida a longo prazo.
- **Reprodução:** comparar `pip freeze` da CI com `packages.txt` dos ZIPs.
- **Correção proposta:** lockfiles com hashes por perfil (pip-tools ou uv), `--require-hashes` e ruff fixado.
- **Teste necessário:** job de CI "locked" que instale exatamente o lock e rode a suíte.

### AUD-17 — Lint mínimo
- **Gravidade:** baixa. **Prioridade:** P3. **Etiqueta:** [FATO]
- **Arquivo e linha:** `pyproject.toml:28`.
- **Evidência:** só E9, F63, F7 e F82. Com F, há 10 F401 e 1 F841.
- **Consequência:** código morto e erros simples passam pela CI.
- **Reprodução:** `ruff check --select F megasena tests`.
- **Correção proposta:** `select = ["F","E","B","UP","SIM"]`, de forma gradual.
- **Teste necessário:** a própria CI.

### AUD-18 — A CLI mascara erros de programação
- **Gravidade:** baixa. **Prioridade:** P3. **Etiqueta:** [FATO]
- **Arquivo e linha:** `megasena/__main__.py:157`.
- **Evidência:** `KeyError` e `TypeError` são tratados como erros de usuário e o traceback é suprimido.
- **Consequência:** dificulta o diagnóstico de bugs.
- **Reprodução:** inspeção.
- **Correção proposta:** capturar só exceções de domínio (`ValueError`, `RuntimeError`, `OSError`, `sqlite3.Error`) e oferecer `--debug` para traceback.
- **Teste necessário:** teste de que um `TypeError` interno produz traceback com `--debug`.

### AUD-19 — `ops.backup`: bloco `except` sem efeito e diretório parcial
- **Gravidade:** baixa. **Prioridade:** P4. **Etiqueta:** [FATO]
- **Arquivo e linha:** `megasena/ops.py:59–76`.
- **Evidência:** `except BaseException: raise`. Em caso de falha, o diretório de destino fica criado e sem manifesto.
- **Consequência:** uma nova tentativa no mesmo caminho falha com `FileExistsError`.
- **Reprodução:** simular falha em `audit_db` durante o backup.
- **Correção proposta:** remover o bloco ou limpar o diretório parcial com segurança (só se estiver vazio).
- **Teste necessário:** teste de falha e repetição.

### AUD-20 — Constantes da campanha fixas no código
- **Gravidade:** baixa. **Prioridade:** P3. **Etiqueta:** [FATO]
- **Arquivo e linha:** `megasena/campaigns.py:109–114, 168–170`.
- **Evidência:** 130.740, 1.950, 6 e "Holm 0,01032" escritos à mão.
- **Consequência:** risco de divergência em relação aos CSV.
- **Reprodução:** inspeção.
- **Correção proposta:** calcular a partir de `portfolio.csv` (com `exact_events`) e `inference.csv`.
- **Teste necessário:** teste de consistência entre o painel e os CSV.

### AUD-21 — BH sob dependência negativa
- **Gravidade:** baixa. **Prioridade:** P3. **Etiqueta:** [FATO]
- **Arquivo e linha:** `megasena/inference.py:73–74`.
- **Evidência:** as contagens das dezenas somam 6n (dependência negativa, sem PRDS). Com BY, a dezena 26 fica em 0,072 e a 10 em 0,170.
- **Consequência:** o BH pode não controlar a FDR.
- **Reprodução:** `stats_independent.py`.
- **Correção proposta:** relatar BY como controle válido sob dependência arbitrária e manter o BH como exploratório.
- **Teste necessário:** teste unitário do BY.

### AUD-22 — Evidências brutas ausentes do repositório
- **Gravidade:** média. **Prioridade:** P1. **Etiqueta:** [FATO]
- **Arquivo e linha:** `docs/experiments/2026-12-11-12/evidence/README.md:3`; `evidence-manifest.json`.
- **Evidência:** a pasta `evidence/` contém só README. Os 3 ZIPs e os 102 hashes internos não estão disponíveis.
- **Consequência:** XGBoost, LSTM, GRU e Transformer, além dos tempos de HPC, CUDA e dos logs, não são verificáveis por terceiros. O manifesto verifica integridade, mas não autenticidade (SHA-256 sem assinatura).
- **Reprodução:** `ls docs/experiments/2026-12-11-12/evidence`.
- **Correção proposta:** depois de revisar os dados pessoais, publicar os ZIPs (por exemplo como anexo de release, Zenodo com DOI, ou Git LFS) e assinar o manifesto (por exemplo com chave GPG ou Sigstore).
- **Teste necessário:** executar `verify-experiment-evidence.py` na CI sobre os ZIPs publicados.

### AUD-23 — Repetição de 5 dezenas entre os concursos 308 e 309 não discutida
- **Gravidade:** baixa. **Prioridade:** P2. **Etiqueta:** [FATO] + [SUSPEITA]
- **Arquivo e linha:** `docs/experiments/2026-12-11-12/data/patterns.csv` (linha k=5: `previous_overlap` = 1).
- **Evidência:** 308 (27/10/2001: 04-11-25-29-39-55) e 309 (31/10/2001: 04-11-25-39-50-55). P(pelo menos uma no histórico) = 1,99%.
- **Consequência:** é o único motor da rejeição na versão não agrupada (AUD-02), e um erro de transcrição histórico não pode ser descartado.
- **Reprodução:** `stats_independent.py` (`overlap_ge4_pairs`).
- **Correção proposta:** conferir no registro oficial (PDF ou XLSX da CAIXA) e documentar o resultado.
- **Teste necessário:** não se aplica (verificação de dados).

### AUD-24 — Inconsistências operacionais na documentação
- **Gravidade:** baixa. **Prioridade:** P3. **Etiqueta:** [FATO]
- **Arquivo e linha:** `docs/STARGATE.md:14` (tmux) contra `docs/experiments/2026-12-11-12/REPRODUCIBILITY.md:49` (nohup, sem tmux); `docs/STARGATE.md:23` (`data/sync.lock`) contra `scripts/daily.sh:7` (`data/.daily.lock`).
- **Evidência:** são dois locks diferentes para coletores do mesmo banco.
- **Consequência:** o cron do STARGATE e o `daily.sh` podem coletar ao mesmo tempo. O `BEGIN IMMEDIATE` evita corrupção, mas não a contenção.
- **Reprodução:** leitura.
- **Correção proposta:** um único lock documentado e uma única recomendação de execução prolongada.
- **Teste necessário:** teste de lock compartilhado entre os dois caminhos.

### AUD-25 — Causa do SIGILL no Xeon 5160
- **Gravidade:** informativa. **Prioridade:** P3. **Etiqueta:** [INFERÊNCIA]
- **Arquivo e linha:** `docs/experiments/2026-12-11-12/REPRODUCIBILITY.md:17`.
- **Evidência:** desde a versão 2.4, as rodas do NumPy exigem x86-64-v2; o Woodcrest não tem SSE4.1, SSE4.2 nem POPCNT.
- **Consequência:** o ambiente científico não roda no master.
- **Reprodução:** `grep -o -w 'sse4_1\|sse4_2\|popcnt' /proc/cpuinfo | sort -u` no Stargate.
- **Correção proposta:** documentar, e fixar NumPy < 2.4 ou compilar com `-Dcpu-baseline=none` num ambiente dedicado.
- **Teste necessário:** a sondagem já existente em `install.sh`.

### AUD-26 — `CC ?= gcc` sem efeito
- **Gravidade:** informativa. **Prioridade:** P4. **Etiqueta:** [FATO]
- **Arquivo e linha:** `hpc/Makefile:1`.
- **Evidência:** o make usou `cc` (registro do build).
- **Consequência:** o compilador real depende do sistema.
- **Reprodução:** `make -C hpc cpu -n`.
- **Correção proposta:** usar `CC = gcc` ou registrar `$(CC) --version` nos relatórios.
- **Teste necessário:** não se aplica.

### AUD-27 — Redução OpenMP por `critical` e alerta do TSan
- **Gravidade:** informativa. **Prioridade:** P4. **Etiqueta:** [FATO] + [INFERÊNCIA]
- **Arquivo e linha:** `hpc/native/cpu.c:18–27`.
- **Evidência:** o TSan relata uma corrida em cpu.c:26; a sincronização da libgomp não é instrumentada.
- **Consequência:** ruído em análises dinâmicas.
- **Reprodução:** `gcc -fsanitize=thread -fopenmp …`.
- **Correção proposta:** `#pragma omp parallel for reduction(+:hist[:7])`.
- **Teste necessário:** histograma idêntico com 1, 2, 3 e 16 threads (já existe parcialmente).

### AUD-28 — Contenção de atômicos no CUDA
- **Gravidade:** baixa (desempenho). **Prioridade:** P4. **Etiqueta:** [INFERÊNCIA]
- **Arquivo e linha:** `hpc/native/cuda.cu:7–14`.
- **Evidência:** um `atomicAdd` em memória compartilhada por amostra, com 7 contadores.
- **Consequência:** a vazão fica limitada por contenção.
- **Reprodução:** perfilar com Nsight Compute.
- **Correção proposta:** contadores por thread em registradores e redução por bloco.
- **Teste necessário:** histograma idêntico ao da CPU.

### AUD-29 — Escalonamento estático na enumeração
- **Gravidade:** informativa. **Prioridade:** P4. **Etiqueta:** [HIPÓTESE]
- **Arquivo e linha:** `hpc/native/cpu.c:23`.
- **Evidência:** o custo do desranqueamento cresce com o maior elemento da combinação, que varia com o rank.
- **Consequência:** possível desequilíbrio entre threads.
- **Reprodução:** medir o tempo por thread.
- **Correção proposta:** `schedule(dynamic, 65536)` ou `guided` para o modo `enumerate`.
- **Teste necessário:** benchmark comparativo.

### AUD-30 — Protocolo prospectivo de 200 concursos tem poder de cerca de 1%
- **Gravidade:** média (desenho da v2). **Prioridade:** P1 para a fase prospectiva. **Etiqueta:** [FATO] (simulação) + [INFERÊNCIA]
- **Arquivo e linha:** `docs/PREDICTABILITY.md:11`.
- **Evidência:** simulação honesta de um e-processo pré-registrado (verdade com direção aleatória, passado e futuro simulados, encolhimento λₜ = s/(s+5,4/nₜ)). Com o efeito pontual (Σd² = 10⁻³), a probabilidade de rejeitar até T = 200, 500, 1.000, 2.000 e 4.000 foi de 0,7%, 13%, 44%, 82% e 97%, com mediana de cerca de 1.135 concursos. Com o efeito no limite inferior do IC (2,3×10⁻⁴), foi de 26% até 6.000 concursos. Sob H0, 2,9% até 2.000 (1.500 trajetórias), abaixo de 5%, como o limiar de Ville garante.
- **Consequência:** um estudo de 200 concursos quase certamente terminará inconclusivo mesmo que o efeito seja real.
- **Reprodução:** `scripts_auditoria/eprocess_honest.py`.
- **Correção proposta:** planejar como estudo sequencial aberto (com e-processo, parada opcional válida) de horizonte longo, com critérios de futilidade e relatórios intermediários pré-definidos, e declarar o poder esperado por horizonte.
- **Teste necessário:** a própria simulação versionada no repositório.

### AUD-31 — Data de commit não é carimbo temporal confiável
- **Gravidade:** média (desenho da v2). **Prioridade:** P1 para a fase prospectiva. **Etiqueta:** [FATO]
- **Arquivo e linha:** `docs/PREDICTABILITY.md:11` ("commit público ou outro carimbo confiável").
- **Evidência:** as datas de autor e de commit no Git são definidas pelo cliente e podem ser falsificadas.
- **Consequência:** o pré-registro pode ser contestado.
- **Reprodução:** `GIT_COMMITTER_DATE=… git commit`.
- **Correção proposta:** carimbo RFC 3161 (TSA independente) ou OpenTimestamps sobre o hash da previsão, mais publicação em arquivo externo (Zenodo ou Software Heritage) antes do sorteio. Registrar também o horário do push no servidor.
- **Teste necessário:** script de verificação do carimbo antes da avaliação de cada concurso.

### AUD-32 — Faltam testes de validade estatística
- **Gravidade:** média. **Prioridade:** P2. **Etiqueta:** [FATO]
- **Arquivo e linha:** `tests/test_v2.py:28–33` (`test_infer` só testa determinismo e tamanhos), e a suíte em geral.
- **Evidência:** não há teste de tamanho (p uniforme sob H0), nem valores de referência independentes, nem teste da correção 54/59.
- **Consequência:** uma regressão que mantivesse o determinismo e quebrasse a calibração passaria.
- **Reprodução:** inspeção.
- **Correção proposta:** teste de tamanho com R pequeno e muitas bases sintéticas; valores de referência fixos (por exemplo X² e p assintótico corrigido de uma base sintética conhecida); teste de `binomial_pvalues` contra `scipy.stats.binomtest` quando disponível.
- **Teste necessário:** os próprios testes propostos.

### AUD-33 — Caminho pessoal em documento público
- **Gravidade:** informativa. **Prioridade:** P4. **Etiqueta:** [FATO]
- **Arquivo e linha:** `docs/experiments/2026-12-11-12/REPRODUCIBILITY.md:107, 109`.
- **Evidência:** `/mnt/c/Users/spero/Downloads`.
- **Consequência:** exposição mínima do nome de usuário.
- **Reprodução:** leitura.
- **Correção proposta:** usar `"$DOWNLOADS"`.
- **Teste necessário:** não se aplica.

### AUD-34 — Formato antigo de licença no pyproject
- **Gravidade:** informativa. **Prioridade:** P4. **Etiqueta:** [FATO]
- **Arquivo e linha:** `pyproject.toml:11`.
- **Evidência:** `license = {text = …}`; a PEP 639 recomenda uma expressão SPDX em string mais `license-files`.
- **Consequência:** avisos de depreciação em versões recentes do setuptools.
- **Reprodução:** `python -m build`.
- **Correção proposta:** `license = "GPL-3.0-only"` e `license-files = ["LICENSE"]`.
- **Teste necessário:** construção do pacote na CI.

### AUD-35 — CITATION.cff incompleto
- **Gravidade:** informativa. **Prioridade:** P4. **Etiqueta:** [FATO]
- **Arquivo e linha:** `CITATION.cff`.
- **Evidência:** sem `date-released`, `commit`, `identifiers` nem ORCID (o projeto reconhece isso).
- **Consequência:** citação menos precisa.
- **Reprodução:** leitura.
- **Correção proposta:** completar no momento da release estável.
- **Teste necessário:** `cffconvert --validate` na CI.

### AUD-36 — Limite de zip-bomb confia no tamanho declarado
- **Gravidade:** baixa. **Prioridade:** P4. **Etiqueta:** [FATO]
- **Arquivo e linha:** `megasena/bulk.py:87–89`.
- **Evidência:** soma de `ZipInfo.file_size`, valor declarado no próprio ZIP.
- **Consequência:** um XLSX malicioso poderia declarar tamanhos falsos. O risco é baixo, porque a origem é fixa e o arquivo local é escolhido pelo operador.
- **Reprodução:** construir um ZIP com cabeçalho falsificado.
- **Correção proposta:** descompactar em fluxo com contador real de bytes, ou limitar a razão de compressão por entrada.
- **Teste necessário:** teste com ZIP de tamanho falsificado.

### AUD-37 — MILP declara variáveis de cobertura como inteiras
- **Gravidade:** informativa. **Prioridade:** P4. **Etiqueta:** [FATO]
- **Arquivo e linha:** `megasena/optimization.py:117`.
- **Evidência:** `integrality=np.ones(n+m)`.
- **Consequência:** ramificação desnecessária; o tempo limite foi atingido em U12.
- **Reprodução:** comparar com `integrality=[1]*n+[0]*m`.
- **Correção proposta:** relaxar y_s.
- **Teste necessário:** `test_milp_matches_exact` (já existe).

### AUD-38 — Estratégia "frequency" com inclinação fraca
- **Gravidade:** baixa. **Prioridade:** P3. **Etiqueta:** [FATO] + [INFERÊNCIA]
- **Arquivo e linha:** `megasena/analysis.py:71–73`.
- **Evidência:** pesos 1+frequência, com variação relativa de cerca de 6% entre dezenas na base completa.
- **Consequência:** o backtest tem pouco poder para testar a hipótese "dezenas quentes".
- **Reprodução:** inspeção e aritmética.
- **Correção proposta:** testar a hipótese com o teste por martingal (§6.7) ou com estratégias top-k pré-especificadas.
- **Teste necessário:** teste de poder com dados sintéticos viesados.

### AUD-39 — Atributos de identidade e perda sem estrutura conjunta
- **Gravidade:** informativa. **Prioridade:** P3. **Etiqueta:** [FATO]
- **Arquivo e linha:** `megasena/ml.py:34–38`; `megasena/ml_deep.py:38`.
- **Evidência:** atributos n/60 e paridade; BCE independente por dezena.
- **Consequência:** viés por posição e ausência de verossimilhança conjunta.
- **Reprodução:** inspeção.
- **Correção proposta:** modelar diretamente q(S) (§12 da proposta) e avaliar pela log-verossimilhança conjunta.
- **Teste necessário:** comparação em dados sintéticos com efeito conhecido.

### AUD-40 — Variância teórica da soma não informada
- **Gravidade:** informativa. **Prioridade:** P4. **Etiqueta:** [FATO]
- **Arquivo e linha:** `docs/experiments/2026-12-11-12/README.md:25`.
- **Evidência:** a teórica é 1.647,0 e a observada 1.596,8; P(≤ observado) = 0,10.
- **Consequência:** comparação incompleta.
- **Reprodução:** `stats_independent.py`.
- **Correção proposta:** incluir a referência teórica e o valor-p.
- **Teste necessário:** não se aplica.

### AUD-41 — Branches integradas mantidas no remoto
- **Gravidade:** informativa. **Prioridade:** P4. **Etiqueta:** [FATO]
- **Arquivo e linha:** refs remotos `feat/scientific-lab-v0.1…v1.0`, `fix/…`, `docs/…`, `feat/…-20261212`.
- **Evidência:** 14 branches já integradas: 9 por ancestralidade e 5 por squash com árvore idêntica.
- **Consequência:** ruído e risco de instalação equivocada (ver AUD-04).
- **Reprodução:** `git merge-base --is-ancestor origin/BRANCH origin/main` para as 9 e `git diff --stat pr/N COMMIT_SQUASH` para as 5.
- **Correção proposta:** depois de autorização do autor, arquivar com tags (`archive/v0.x`) e remover as branches.
- **Teste necessário:** não se aplica.

### AUD-42 — Configurações do GitHub e estado da CI não verificados
- **Gravidade:** informativa. **Prioridade:** P2 (verificação do proprietário). **Etiqueta:** [NÃO VERIFICÁVEL]
- **Arquivo e linha:** configurações do repositório.
- **Evidência:** API indisponível nesta auditoria; páginas da PR #7 e de Issues não lidas por limite do serviço de busca.
- **Consequência:** não é possível afirmar a existência de proteção de branch, checks obrigatórios, varredura de segredos, alertas do Dependabot ou o estado das execuções da CI.
- **Reprodução:** `gh api repos/Lucas-Sperotto/megasena-analytics/branches/main/protection`, `gh run list` e `gh issue list --state all`.
- **Correção proposta:** o proprietário confirma e registra o resultado.
- **Teste necessário:** não se aplica.

### AUD-43 — Imports e variáveis não usados
- **Gravidade:** baixa. **Prioridade:** P4. **Etiqueta:** [FATO]
- **Arquivo e linha:** `megasena/data.py:11`, `ml.py:2`, `ops.py:3`, `web.py:5`, `__main__.py:87`, além de 6 arquivos de teste.
- **Evidência:** saída do ruff F401/F841.
- **Consequência:** ruído e manutenção.
- **Reprodução:** `ruff check --select F401,F841`.
- **Correção proposta:** remover.
- **Teste necessário:** lint na CI (AUD-17).

---

# 16. Matriz de riscos

O detalhamento, com probabilidade, impacto, mitigação e responsável sugerido, está em `MATRIZ_DE_RISCOS.csv`. Resumo:

| Risco | Probabilidade | Impacto | Nível |
| --- | --- | --- | --- |
| Interpretação de rejeição global como sinal explorável ou fraude | média | alto | **alto** |
| Conclusão sensível a escolhas analíticas não pré-registradas (AUD-02) | alta | médio | **alto** |
| Protocolo prospectivo inconclusivo por falta de poder (AUD-30) | alta | médio | **alto** |
| Pré-registro contestável por carimbo temporal fraco (AUD-31) | média | alto | **alto** |
| Instalação de branch obsoleta (AUD-04) | média | médio | médio |
| Quebra de dependências ou não reprodutibilidade futura (AUD-01, AUD-16) | média | médio | médio |
| Evidências não auditáveis por terceiros (AUD-22) | alta | médio | médio |
| Exposição pública do dashboard sem autenticação | baixa | alto | médio |
| DoS local do dashboard (AUD-14) | baixa | baixo | baixo |
| Erro histórico de transcrição na base (AUD-23) | baixa | médio | baixo |

---

# 17. Avaliação da maturidade científica

**Nível: 3 de 5. Pesquisa exploratória reprodutível, ainda não confirmatória.** **[INFERÊNCIA]**

| Dimensão | Avaliação |
| --- | --- |
| Formulação de hipóteses e modelo nulo | Muito boa: H0 explícita e Monte Carlo com a estrutura correta |
| Reprodutibilidade computacional | Excelente: tudo o que foi executável foi reproduzido bit a bit |
| Controle de multiplicidade | Bom: Holm por família e BH rotulado como exploratório; falta BY e controle entre famílias |
| Pré-especificação | Parcial: mudança de protocolo sem análise de sensibilidade (AUD-02); recortes temporais *post hoc* |
| Tamanho de efeito e poder | Ausentes no projeto (calculados por esta auditoria) |
| Validação prospectiva | Inexistente (reconhecido); protocolo subdimensionado (AUD-30) |
| Comunicação | Exemplar em cautela; alguns pontos imprecisos (AUD-10, AUD-11) |
| Acesso a evidências | Parcial: derivados públicos e brutos ausentes (AUD-22) |

Para chegar ao nível 4, seria preciso: análise de sensibilidade publicada, tamanhos de efeito, poder e IC, evidências brutas públicas, testes de validade estatística e análise temporal pré-especificada. Para o nível 5: estudo prospectivo pré-registrado, com carimbo temporal confiável, concluído.

---

# 18. Avaliação da maturidade operacional

**Nível: candidata adequada para uso privado supervisionado; não pronta para release estável.** **[INFERÊNCIA]**

| Gate (AUDIT.md) | Situação nesta auditoria |
| --- | --- |
| G01 testes completos | 79 testes OK neste ambiente; os opcionais (PyTorch, XGBoost, PyArrow, MPI, CUDA) foram pulados aqui |
| G02 ML clássico, XGBoost e deep | Clássico reproduzido; XGBoost e deep **[NÃO VERIFICÁVEL]** |
| G03 CPU, MPI e enumeração | CPU e enumeração confirmados; MPI físico pendente |
| G04 fonte oficial | Pendente; base confirmada só contra fontes terceiras |
| G05 dashboard e túnel | Segurança local verificada; túnel não testado |
| G06 a G10 | Fora do alcance desta auditoria; pendentes conforme o projeto |

Bloqueadores para uma release 1.0.0 estável: AUD-04, AUD-16, AUD-22 e AUD-01 (fechar a PR), além dos gates G04 e G06–G10.

---

# 19. Propostas de correção

O plano detalhado, ordenado por prioridade, com critérios de aceite, está em `PLANO_DE_CORRECOES.md`. Síntese:

- **P1:** corrigir ADMIN.md; fechar a PR #13; lockfiles com hashes; publicar e assinar as evidências brutas; relatório de sensibilidade do teste de interseções; redesenhar o protocolo prospectivo com análise de poder e carimbo temporal confiável.
- **P2:** calibração por quantis e inclinação; métricas de ML por período; reinicialização e parada antecipada dos modelos profundos; probabilidades exatas junto da cobertura; speedup apenas com o mesmo binário; análise temporal pré-especificada; testes de validade estatística; conferência oficial dos concursos 308 e 309; atualizar ML.md e INTEGRATION-AUDIT.
- **P3 e P4:** servidor com threads e HEAD; preparação para Cloudflare Access; lint ampliado; exceções da CLI; BY; constantes derivadas dos CSV; harmonizar locks; MILP relaxado; melhorias em CUDA e OpenMP; metadados de licença e citação.

Nenhuma correção foi aplicada por esta auditoria.

---

# 20. Planejamento das próximas versões

| Versão | Escopo | Critério de saída |
| --- | --- | --- |
| 1.0.0rc2 | Itens P1 de engenharia (AUD-01, 04, 16, 22) e documentação (AUD-05, 06, 24) | CI verde com lock; ZIPs públicos verificados na CI |
| 1.0.0 | Gates G01–G10 completos; conferência na fonte oficial (G04) | Tag assinada no commit aceito, com DOI |
| 1.1 | Rigor estatístico: sensibilidade, BY, efeitos e IC, poder, análise temporal, teste por martingal, calibração aprimorada, métricas por período | Relatório de campanha v2 sobre a mesma base, rotulado como exploratório |
| 1.2 | HPC: MPI multinó físico, benchmarks com mesmo binário, IC e afinidade, CUDA com histogramas em registradores | Relatório de escalabilidade reproduzível |
| 2.0 | Fase prospectiva (ver `PROPOSTA_CIENTIFICA_V2.md`): modelo q(S) único pré-registrado, e-processo, carimbo temporal confiável, horizonte longo com futilidade | Pré-registro público antes do primeiro concurso avaliado |

---

# 21. Parecer final

1. **Integridade.** Não foi encontrado nenhum erro de cálculo nos resultados publicados que foi possível verificar. A base congelada coincide com uma compilação pública independente. Todos os experimentos determinísticos executáveis foram reproduzidos de forma idêntica. **[REPRODUZIDO]**
2. **Uniformidade.** A rejeição da uniformidade marginal (Holm ≈ 0,010) é real e robusta a método, gerador e implementação. O efeito é pequeno (cerca de 4% RMS), está concentrado na fase recente do histórico e não é aproveitável: mesmo um oráculo ganharia no máximo cerca de 0,02% de Brier, e nenhum teste walk-forward encontrou informação preditiva robusta. **Ela não demonstra fraude, viés físico persistente nem capacidade preditiva.** **[FATO] + [INFERÊNCIA]**
3. **Ponto mais frágil da interpretação.** É a dependência de uma conclusão em relação a uma escolha de agrupamento (AUD-02) e a heterogeneidade temporal (AUD-03). As duas precisam de relato transparente.
4. **IA.** O fracasso de todos os modelos diante do uniforme é o resultado matematicamente esperado. Não é defeito de implementação: a variância de estimação supera em uma ordem de grandeza qualquer sinal compatível com os dados. Os modelos profundos, porém, devem ser reavaliados com inicialização e treino adequados antes de qualquer conclusão sobre eles.
5. **Otimização.** Ela resolve corretamente problemas de cobertura. A carteira registrada é ótima para as probabilidades de quadra, quina e sena, mas essa otimalidade é trivial (empacotamento) e não altera o valor esperado.
6. **Operação.** A versão atual **não deve** ser publicada como estável antes de corrigir AUD-04, AUD-16 e AUD-22 e de concluir os gates G04 e G06–G10.
7. **Pesquisa futura.** Uma fase prospectiva só faz sentido com expectativa explícita de horizonte longo (cerca de 1.000 a 2.000 concursos para poder razoável sob o efeito estimado, e possivelmente nunca, se o efeito for menor), pré-registro com carimbo temporal confiável e aceitação antecipada de um resultado negativo.

---

# Apêndice A — Reprodução desta auditoria

Os scripts do auditor estão em `scripts_auditoria.zip` (código, saídas JSON e textos). Sequência:

```bash
# 1. Base reconstruída a partir de compilação terceira (verifica dataset_sha256)
python3 load_third.py                    # espera: MATCH d963a69d…
# 2. Reprodução com o código do projeto (cópia isolada, base SQLite isolada)
python3 -m megasena --db DB infer --reps 49999 --seed 42
python3 -m megasena --db DB evaluate --start 2 --end 3097 --games 5 --seeds 42 43 44 45 46 --bootstrap-reps 4999 --block 10
python3 -m megasena --db DB ml --start 41 --end 3097 --models uniform bayes logistic forest mlp ensemble --lookback 20 --refit 50 --train-window 500 --bootstrap-reps 4999 --block 10 --seed 42
make -C hpc cpu && hpc/bin/c enumerate 50063860 42 && hpc/bin/c simulate 100000000 42
# 3. Análises independentes do auditor
gcc -O3 -fopenmp mc_global.c -o mc_global -lm && ./mc_global 1000000 20261212
gcc -O3 portfolio_exact.c -o portfolio_exact && ./portfolio_exact portfolio6.txt
python3 stats_independent.py; python3 predictive_tests.py; python3 ml_decompose.py
python3 qmodel_eprocess.py; python3 eprocess_honest.py
```

# Apêndice B — Fontes externas consultadas

- Compilações públicas do histórico, usadas só para conferência e nunca como fonte oficial: `github.com/lobistatv/trunfo-lotofacil-dados` (megasena.json, 3.097 concursos), `github.com/guilhermeasn/loteria.json` (1–2797) e `github.com/neliobnjr/megasena`.
- Notas de versão do NumPy 2.4 e documentação de opções de CPU (baseline x86-64-v2).
- PEP 440 (especificadores de versão), via biblioteca `packaging`.
- Literatura de referência citada no texto: Holm (1979); Benjamini & Hochberg (1995); Benjamini & Yekutieli (2001); Politis & Romano (1992); Ville (1939); Vovk & Wang (2021); Ramdas et al. (2023); Chen, Dempster & Liu (1994); Hájek (1964); Dawid (1984); Gneiting & Raftery (2007).

# Apêndice C — Itens não verificáveis nesta auditoria

Os 3 ZIPs de evidência e os 102 hashes internos; os JSON completos de ML; os backups SQLite e a tabela `revisions` do autor; XGBoost, LSTM, GRU e Transformer; a execução de CUDA e de MPI; os tempos físicos do Stargate e do MyHoneyBee; o estado da CI, a proteção de branch, a varredura de segredos e os alertas do Dependabot; Issues; o estado individual das PRs #6–#9 na interface; a autenticidade contra a fonte oficial da CAIXA; e as execuções preliminares citadas no relatório da campanha.
