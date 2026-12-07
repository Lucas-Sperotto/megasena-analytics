# Manual do usuário — v1.0.0rc1

Laboratório de estatística, probabilidade, otimização, HPC e IA. Software de pesquisa, sem apostas reais e sem promessa de retorno. O modelo nulo assume sorteios uniformes independentes de seis dezenas sem reposição. Não há evidência prospectiva de vantagem preditiva.

## Primeira execução
Na raiz do repositório, Linux com Python 3.10+ e venv:
    bash scripts/install.sh science
    .venv/bin/python -m megasena bulk
    .venv/bin/python -m megasena sync
    .venv/bin/python -m megasena audit-db

Se o XLSX oficial falhar, baixe o arquivo oficial manualmente e use bulk --file PATH ou apenas sync. Não invente dados ausentes. A sincronização inicial via API pode ser lenta. Não execute coletores simultaneamente. Uma base contínua desde concurso 1 é necessária. O audit-db verifica integridade interna, não autenticidade da fonte.

## Experimentos
    .venv/bin/python -m megasena report
    .venv/bin/python -m megasena infer --reps 199
    .venv/bin/python -m megasena pipeline --id baseline-01
    .venv/bin/python -m megasena pipeline --id baseline-01 --resume

O pipeline requer ao menos 42 concursos e usa parâmetros conservadores. Veja config/pipeline.json. Resultados em data/experiments/ e reports/. Escolha ID novo para nova execução. Não reutilize configuração ou código alterado em retomadas.

## Interface
    .venv/bin/python -m megasena serve --port 8766 --reports reports

Abra http://127.0.0.1:8766. Para uso remoto, use túnel SSH autorizado (manual do administrador). O painel mostra resultados, não inicia tarefas. Para experimentos avançados veja os manuais EVALUATION, OPTIMIZATION, HPC, ML, DASHBOARD e AUTOMATION. Não exponha publicamente o servidor sem autenticação.
