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

v0.1.0-dev: coleta incremental, SQLite com payload bruto e hash, análise descritiva, teste global de uniformidade por simulação, probabilidades exatas, geração de combinações experimentais, cobertura, backtesting temporal, Monte Carlo multiprocessado, painel local e testes. Próximas versões: ingestão em lote oficial, verificação cruzada de fontes, modelos probabilísticos calibrados, inferência adicional, otimização inteira, MPI/OpenMP/CUDA e avaliação prospectiva. Nenhum resultado histórico foi pré-carregado nem nenhuma superioridade demonstrada.

English: reproducible statistical laboratory for Brazilian Mega-Sena draws. The uniform null model is the baseline; historical patterns are not forecasts. See the methodology for limitations.
