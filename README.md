# Mega-Sena Analytics — 1.1.0

Laboratório científico público de matemática, estatística, otimização combinatória, aprendizado de máquina e computação de alto desempenho. Software GPL-3.0; sem vínculo com a CAIXA, sem apostas reais e sem garantia de previsão ou retorno. Sob sorteios uniformes independentes, todas as combinações distintas de seis dezenas têm a mesma chance de sena.

## Instalar e validar
Linux, Python 3.10+ e venv. Na raiz do checkout:
    bash scripts/install.sh science
    source .venv/bin/activate
    python -m megasena.ops preflight
    python -m megasena bulk
    python -m megasena sync
    python -m megasena audit-db

Se o XLSX falhar, use bulk --file com arquivo oficial local ou sync. A base deve estar contínua desde o concurso 1. Não execute coletores concorrentes. Perfis core (stdlib), science (XLSX, MILP, ML clássico) e full (também XGBoost, Parquet e PyTorch CPU). O instalador não ativa serviços nem baixa sorteios automaticamente. O checkout é necessário para scripts, documentação e backends nativos; pyproject declara os metadados do pacote Python.

## Experimentos
    mkdir -p reports
    python -m megasena report > reports/statistics.json
    python -m megasena infer --reps 199 > reports/inference.json
    python -m megasena evaluate --start 101 --end 200 > reports/evaluation.json
    python -m megasena optimize --numbers 1 2 3 4 5 6 7 8 9 10 11 12 --games 10 --candidates 300 --weights 1 2 1 1 --method compare > reports/optimization.json
    python -m megasena ml --start 101 --end 150 --models uniform bayes > reports/ml.json
    python -m megasena pipeline --id baseline-01
    python -m megasena serve --port 8766

Ajuste os intervalos aos dados disponíveis. O painel é somente leitura e privado (127.0.0.1), sem autenticação própria. Não publique diretamente.

## HPC
    make -C hpc cpu
    python -m megasena hpc --trials 100000 --workers 2
    python -m megasena hpc --mode enumerate --workers 2 --repeats 1

MPI e CUDA são opcionais. Experimentos pesados devem usar nós alocados. Veja [HPC](docs/HPC.md).

## Resultados experimentais

- [Auditoria independente assistida por IA e revisão bibliográfica de 12/12/2026](docs/audits/2026-12-12/README.md): relatórios originais Claude e Gemini, parecer consolidado, triagem dos 43 achados e referências. A v1.1.0 é um marco de engenharia de pesquisa, não uma homologação de produção ou de previsibilidade; a calibração dos testes e o poder prospectivo exigem revisão.

O dashboard em /campaigns navega os resultados históricos versionados, gráficos, calibração, tabelas e carteira registrada. Veja também o [protocolo de pesquisa sobre previsibilidade](docs/PREDICTABILITY.md).

- [Campanha de 11–12/12/2026: relatório integrado, gráficos, tabelas, validação e carteira experimental](docs/experiments/2026-12-11-12/README.md).
- [Protocolo e rastreabilidade](docs/experiments/2026-12-11-12/REPRODUCIBILITY.md).

3.097 concursos; dez modelos comparados sem vantagem preditiva sobre uniforme; CUDA validado fisicamente. Dados e resultados históricos não são recomendações de aposta. MPI, validação oficial independente e análise financeira permanecem pendentes.

## Próxima fase científica

[Gate de engenharia v1.1](docs/audits/2026-12-12/review/ACEITE-V1.1.md): rastreabilidade do aceite, execução longa, integridade, backup e dependências. Aceite técnico documentado; ver [escopo de lançamento](docs/RELEASE.md).

[Fundamentos v2 e gates de implementação](docs/audits/2026-12-12/review/FUNDAMENTOS-V2.md). Os seis textos prioritários foram recebidos; a proposta inicial não substitui revisão integral, validação prospectiva ou aceite.

## Documentação
- [Usuário](docs/USER.md), [Administrador](docs/ADMIN.md), [Stargate](docs/STARGATE.md).
- [Metodologia](docs/METHODOLOGY.md), [Avaliação](docs/EVALUATION.md), [Otimização](docs/OPTIMIZATION.md), [IA](docs/ML.md).
- [Dashboard](docs/DASHBOARD.md), [Automação](docs/AUTOMATION.md), [Auditoria](docs/AUDIT.md), [Release](docs/RELEASE.md), [Histórico](CHANGELOG.md).

## Aceite
    bash scripts/acceptance.sh
    PYTHON=.venv/bin/python NATIVE=1 EXACT=1 bash scripts/acceptance.sh

A segunda linha requer recursos alocados e compiladores. Examine skips e evidências. O núcleo core foi aceito fisicamente no Stargate, e CUDA/ML no MyHoneyBee; a validação independente dos dados oficiais e os gates de implantação continuam pendentes. Não há evidência de vantagem preditiva prospectiva. Não habilite os serviços antes do aceite.
