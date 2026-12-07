# Protocolo científico

Hipótese nula: cada concurso seleciona seis dezenas uniformemente, sem reposição, independentemente de concursos anteriores. C(60,6)=50.063.860. Para um jogo fixo, P(X=k)=C(6,k)C(54,6-k)/C(60,6). Para m jogos distintos, P(sena)=m/C(60,6). Não há benefício preditivo garantido.

O relatório compara frequências, intervalos, pares, trios, paridade, soma e repetições. O teste de Pearson usa referência Monte Carlo com a mesma estrutura sem reposição; não usa a distribuição qui-quadrado multinomial ingênua. Valor-p corrigido (b+1)/(R+1), resolução limitada por R. O teste global não detecta todos os tipos de dependência. Análises de pares e trios são descritivas, não testes de significância.

Backtesting walk-forward: usa somente o histórico anterior a cada concurso. Mesmo número de combinações distintas por estratégia. Métricas: histograma de acertos e concursos com pelo menos uma quadra. Comparar resultados por várias sementes e separar um período final antes de escolher hiperparâmetros. Ainda não há correção de múltiplas comparações, intervalos de confiança por concurso, avaliação prospectiva ou cálculo de retorno financeiro. Não selecionar estratégias a partir do próprio conjunto de teste.

Geração ponderada por frequência, recente e atraso é experimental; sob H0 não altera probabilidade marginal de uma combinação. A estratégia diverse escolhe entre candidatos o maior número de subconjuntos de quatro dezenas novos; heurística, sem garantia de ótimo. Cobertura de subconjuntos não equivale diretamente à probabilidade de quadra. Simulações de sorteios sintéticos independentes usam sementes registradas e chunks fixos; não inferem resultados futuros.

Fonte primária: https://servicebus2.caixa.gov.br/portaldeloterias/api/megasena. Endpoint não é contrato público estável. O coletor preserva JSON normalizado, hash e data de captura; não é cópia byte a byte da resposta. Mudanças em dezenas ou data exigem intervenção manual. Campos financeiros não são analisados nesta versão. Confirmar dados contra arquivo oficial antes de publicar pesquisa.

## Roadmap
- v0.2: importação em lote, histórico de revisões, exportação CSV/Parquet, testes de independência e múltiplas comparações.
- v0.3: backtesting com intervalos, baselines repetidos e avaliação prospectiva; custos históricos validados.
- v0.4: otimização combinatória exata/heurística e comparação por orçamento.
- v0.5: MPI, OpenMP, CUDA, benchmarks e integração Slurm.
- v0.6: modelos probabilísticos e ML comparados com baseline uniforme.
