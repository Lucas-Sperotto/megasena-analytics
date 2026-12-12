# Protocolo científico

Hipótese nula: cada concurso seleciona seis dezenas uniformemente, sem reposição, independentemente de concursos anteriores. C(60,6)=50.063.860. Para um jogo fixo, P(X=k)=C(6,k)C(54,6-k)/C(60,6). Para m jogos distintos, P(sena)=m/C(60,6). Não há benefício preditivo garantido.

O relatório compara frequências, intervalos, pares, trios, paridade, soma e repetições. O teste de Pearson usa referência Monte Carlo com a mesma estrutura sem reposição; não usa a distribuição qui-quadrado multinomial ingênua. Valor-p corrigido (b+1)/(R+1), resolução limitada por R. O teste global não detecta todos os tipos de dependência. O relatório descritivo de pares/trios não é teste; infer executa testes binomiais exatos para pares e dezenas.

Backtesting walk-forward: usa somente o histórico anterior a cada concurso. Mesmo número de combinações distintas por estratégia. Métricas: histograma de acertos e concursos com pelo menos uma quadra. Comparar resultados por várias sementes e separar um período final antes de escolher hiperparâmetros. A v0.2 acrescentou Holm e BH exploratório por família; v0.3 acrescentou bootstrap por concurso e análise econômica condicionada a dados fornecidos. Avaliação prospectiva continua pendente. Não selecionar estratégias a partir do próprio conjunto de teste.

Geração ponderada por frequência, recente e atraso é experimental; sob H0 não altera probabilidade marginal de uma combinação. A estratégia diverse escolhe entre candidatos o maior número de subconjuntos de quatro dezenas novos; heurística, sem garantia de ótimo. Cobertura de subconjuntos não equivale diretamente à probabilidade de quadra. Simulações de sorteios sintéticos independentes usam sementes registradas e chunks fixos; não inferem resultados futuros.

Fonte primária: https://servicebus2.caixa.gov.br/portaldeloterias/api/megasena. Endpoint não é contrato público estável. O coletor preserva JSON normalizado, hash e data de captura; não é cópia byte a byte da resposta. Mudanças em dezenas ou data exigem intervenção manual. A análise econômica usa CSV externo documentado ou cenários explícitos; não presume disponibilidade de premiações na planilha. Confirmar dados contra arquivo oficial antes de publicar pesquisa.

## Histórico de marcos
- v0.2: importação em lote, histórico de revisões, exportação CSV/Parquet, testes de independência e múltiplas comparações.
- v0.3: backtesting com intervalos, baselines repetidos e avaliação prospectiva; custos históricos validados.
- v0.4: otimização combinatória exata/heurística e comparação por orçamento.
- v0.5: MPI, OpenMP, CUDA, benchmarks e integração Slurm.
- v0.6: modelos probabilísticos e ML comparados com baseline uniforme.

## Protocolo v0.2
A importação em lote aceita cabeçalhos Concurso, Data do Sorteio (também Data Sorteio) e Bola1 a Bola6 (normalizados). Preserva o XLSX baixado por SHA-256 e registra a origem das linhas; cada importação é atômica e conflitos não substituem dados existentes. O JSON de uma linha XLSX é uma projeção, não um payload original da API. A tabela revisions registra versões observadas; dados legados são registrados ao reencontrar o concurso, não há reconstrução retroativa de payloads perdidos. O comando sync preenche lacunas e consulta o último concurso, mas não verifica todos os concursos em duas fontes automaticamente.

infer testa globalmente frequência, distribuição de interseções consecutivas e máximo desvio de coocorrência temporal por dezena. Cada réplica sorteia uniformemente seis sem reposição, preservando dependências dentro do concurso. Holm controla FWER na família dos três testes globais. Testes individuais exatos binomiais usam p=0,1 para dezenas e p=15/1770 para duplas, com Holm separadamente nas famílias de 60 e 1770. BH é apresentado somente como exploração: suas condições sob dependência não foram demonstradas. Não há controle global entre famílias. Valores-p não medem capacidade preditiva. A resolução dos testes Monte Carlo é 1/(R+1). As simulações são sequenciais nesta versão; usar nó computacional para muitas réplicas.

## v0.3
See [Evaluation protocol](EVALUATION.md): repeated-seed chronological evaluation, frozen end, paired contest-block intervals and optional explicitly sourced financial scenarios. No prospective validation or actual payout counterfactual yet performed.

## v0.4
See [Combinatorial optimization](OPTIMIZATION.md) for finite candidate pools, covering designs, weighted multiobjective optimization, exact enumeration, MILP and exact union probabilities. The model assumes uniform draws and does not infer a predictive edge.

## v0.5
See [HPC guide](HPC.md). Independent-index deterministic SplitMix-style integer sampling, unbiased bounded reduction and rejection of duplicates; reference Python implements the same algorithm, separate from the v0.1 simulator. Exact lexicographic enumeration checks the hypergeometric histogram. Cross-backend histogram agreement is a reproducibility test, not validation of all RNG statistical properties.

## v0.6
See [Machine learning protocol](ML.md). Marginal probability models with strict past-only features, scheduled refits, Brier/log loss and paired block bootstrap. Uniform is mandatory. No predictive advantage or prospective validation demonstrated. Isolation Forest is a separate descriptive anomaly method.

## Revisão RC1
A simulação Python deriva sementes por SHA-256 de (seed, bloco), evitando reutilização sistemática de blocos entre sementes consecutivas. O teste de interseções agrupa 4, 5 e 6 em 4+, tanto na amostra quanto nas réplicas. Os protocolos são identificados nos JSON; resultados anteriores a essa revisão não devem ser comparados como se fossem o mesmo protocolo.

## Sensibilidade pós-auditoria (exploratória)

Preservam-se os três testes globais RC1, semente, algoritmo e ajuste Holm original. O objeto sensitivity acrescenta Pearson de interseções com sete categorias (0–6), calibrado pelas mesmas réplicas; uma única observação extrema pode dominar a estatística. Sob H0 iid uniforme, os tamanhos das interseções consecutivas são iid hipergeométricos: condicionando no passado, a distribuição de |S_(t-1) ∩ S_t| é a mesma para todo S_(t-1). Assim o número de interseções >=5 é binomial com n=T-1 e p=325/50063860; calcula-se cauda superior exata. O ajuste Holm expandido inclui os três testes originais e estes dois adicionais. Trata-se de sensibilidade escolhida após olhar os dados, não de teste confirmatório independente. O fator de Joe (59/54) reescala Pearson marginal para referência assintótica qui-quadrado 59, mas o valor-p Monte Carlo é o mesmo; não contar como nova evidência. Acrescenta-se BY nas famílias de dezenas e pares, preservando BH exploratório. Nenhuma campanha histórica é reescrita. Validar tamanho/poder em simulação independente antes de declarar AUD-02/21/32 encerrados.
