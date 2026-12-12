# Campanha experimental de 11–12/12/2026

**Mega-Sena Analytics 1.0.0rc1 — relatório científico e de engenharia.** Base congelada de 3.097 concursos (11/03/1996 a 10/12/2026), 18.582 dezenas observadas. Não é uma previsão de loteria, recomendação de investimento ou alegação de irregularidade.

## Índice e evidências

- [Protocolo, comandos, ambiente e execução](REPRODUCIBILITY.md)
- [Carteira experimental de seis jogos](PORTFOLIO.md)
- [Manifesto SHA-256 e revisões](evidence-manifest.json)
- [Tabelas CSV](data/) e [gráficos SVG](figures/)
- [Verificador dos arquivos originais](../../../scripts/verify-experiment-evidence.py)

Os três arquivos originais enviados pelo autor foram inspecionados: CRC íntegro e 48 + 19 + 35 = 102 hashes internos válidos. Os CSV aqui são transcrições/derivações compactas dos JSON originais, não substitutos dos relatórios completos. Os ZIPs originais (incluindo previsões individuais, testes, logs, ambiente e CSV histórico) devem ser preservados separadamente; o manifesto registra seus hashes e o procedimento de importação. Não se confunde integridade interna com confirmação independente da fonte CAIXA.

| Rodada | ID UTC | Duração | Resultado |
| --- | --- | --- | --- |
| Stargate | 20261211T125746Z | 31min54s | 15 etapas OK; 6 falhas generate; 5 indisponibilidades |
| PR14 / Stargate | 20261211T170846Z | aceite | 66 testes gerais + 5 nativos; 6/6 estratégias corrigidas |
| MyHoneyBee | 20261212T123308Z | 15min30s | 13/13 etapas OK; 76/77 testes; MPI pulado |

O aceite do PR14 usa a mesma base congelada; a validação não é uma nova amostra. A PR15 foi integrada após CI e teste físico CUDA (11/11 testes ML). Código de experimentos: manifesto; merges PR14 d6501cdd0bbb0c3329667f6b68f791a8d4bf5cbf e PR15 0607343a264376c55253e4cd0058c24c541b1612.

## 1. Estatística descritiva e inferência

Sob H0, sorteios independentes uniformes sem reposição, a frequência esperada de cada dezena é 309,7 (3.097 × 6/60). A soma média é 183,057475 versus 183 teórico; variância observada 1596,763891. Contagens reproduzidas do histórico CSV. A dezena 10 aparece 365 vezes (+17,86%); 26 aparece 250 vezes (-19,28%).

![Frequências](figures/frequencies.svg)

| Teste global | Estatística | p Monte Carlo | Holm |
| --- | --- | --- | --- |
| uniformity | 84.9615757184372 | 0.00344 | 0.01032 |
| overlap_distribution | 7.63873482988681 | 0.1035 | 0.11632 |
| max_lag1 | 20.96 | 0.05816 | 0.11632 |
49.999 réplicas, seed 42, resolução 0,00002. Teste de uniformidade: rejeita a 5%; interseções consecutivas e lag-1 não rejeitam. Resultado preliminar com 3.095 concursos/199 réplicas: Holm 0,045; 3.097/9.999: 0,0108; 3.097/49.999: 0,01032. As bases se sobrepõem; não são confirmações independentes. Valor-p não é probabilidade de H0 verdadeira.

| Dezena | Contagem | p bruto | Holm | BH exploratório |
| --- | --- | --- | --- | --- |
| 26 | 250 | 0.000256 | 0.015365 | 0.015365 |
| 10 | 365 | 0.001209 | 0.071326 | 0.036268 |
| 21 | 262 | 0.004016 | 0.232925 | 0.080319 |
| 55 | 265 | 0.007002 | 0.399139 | 0.105037 |
| 53 | 352 | 0.012883 | 0.721443 | 0.154595 |
| 15 | 276 | 0.044720 | 1.000000 | 0.447204 |

Apenas 26 rejeita a 5% por Holm entre 60; BH exploratório também sinaliza 10, mas a dependência não foi validada. Pares: 1.770 testes, menor Holm 0,954428 e menor BH 0,513845; nenhum significativo. Pares mais frequentes: 05–27 e 36–53 (43); 04–52, 38–53 e 23–53 (42), esperado 26,24576. Trios: 34.220 possíveis, máximos de 8 ocorrências; análise descritiva, não teste de todos os trios. Três pares/ímpar: 955/3097 = 30,84%; pelo menos um par consecutivo: 1301/3097 = 42,01%; nenhuma repetição anterior: 1609/3096 = 51,97%.

![Interseções](figures/patterns.svg)

| Dezena | 1–1000 (%) | 1001–2000 (%) | 2001–3097 (%) |
| --- | --- | --- | --- |
| 26 | 7.60 | 8.80 | 7.84 |
| 10 | 9.20 | 13.30 | 12.76 |
| 21 | 9.20 | 8.50 | 7.75 |
| 55 | 8.50 | 8.70 | 8.48 |
| 53 | 11.40 | 11.30 | 11.39 |
Recortes escolhidos retrospectivamente: descrição, não teste independente. Não inferir causa física, fraude ou previsibilidade.

## 2. Backtesting

Concursos 2–3097, 5 jogos × 5 sementes (42–46) × 6 estratégias = 464.400 jogos simulados, 77.400 por estratégia. A unidade de bootstrap é concurso, não jogo ou semente (4.999 réplicas, blocos de 10). Sem valores financeiros históricos validados.

| Estratégia | Acertos médios | Quadras | Quinas | Senas | Delta vs uniforme |
| --- | --- | --- | --- | --- | --- |
| uniform | 0.601848 | 31 | 1 | 0 | 0.000000 |
| frequency | 0.602054 | 29 | 2 | 0 | 0.000207 |
| recent | 0.602972 | 38 | 1 | 0 | 0.001124 |
| overdue | 0.598088 | 22 | 1 | 0 | -0.003760 |
| balanced | 0.599289 | 38 | 0 | 0 | -0.002558 |
| diverse | 0.598979 | 32 | 0 | 0 | -0.002868 |
190 quadras, 5 quinas, zero senas. Todos os IC pontuais de diferença média incluem zero. O backtest isolado seed 42 teve 17 concursos com algum 4+ na balanceada versus 9 uniforme; o multissemente não confirmou vantagem.

![Backtesting](figures/backtest.svg)

## 3. ML e calibração

Walk-forward: 41–3097 (3.057 alvos), lookback 20, refit 50, treino móvel até 500, 5 épocas, seed 42, 4.999 réplicas bootstrap blocos de 10. Dez modelos × 3.057 × 60 = 1.834.200 previsões marginais. Bayes usa todo passado com prior Beta(1,9); ensemble combina Bayes, logística e forest. Probabilidades marginais somam seis, não formam lei conjunta de jogos.

| Modelo | Brier | Log loss | Treino | Aumento Brier (%) |
| --- | --- | --- | --- | --- |
| uniform | 0.09000000 | 0.32508297 | analytic | 0.000 |
| logistic | 0.09002582 | 0.32522576 | cpu | 0.029 |
| ensemble | 0.09002857 | 0.32524030 | cpu | 0.032 |
| forest | 0.09009018 | 0.32557044 | cpu | 0.100 |
| bayes | 0.09009897 | 0.32565212 | analytic | 0.110 |
| xgboost | 0.09012427 | 0.32567309 | cuda | 0.138 |
| mlp | 0.09017820 | 0.32608644 | cpu | 0.198 |
| lstm | 0.09028147 | 0.32661163 | cuda | 0.313 |
| transformer | 0.09029644 | 0.32675995 | cuda | 0.329 |
| gru | 0.09030339 | 0.32681320 | cuda | 0.337 |
![Brier](figures/ml-brier.svg)

![Log loss](figures/ml-logloss.svg)

Todos os nove alternativos apresentaram erro maior e IC pontuais acima de zero nas duas métricas. Intervalos exploratórios, não corrigidos conjuntamente; não generalizar para todo modelo ou futuro. O desempenho ruim dos modelos mais complexos é compatível com ajuste ao ruído, sem provar overfitting. Calibração em [CSV](data/calibration.csv) (probabilidades arredondadas a 8 casas; bins muito pequenos não sustentam interpretação). Os modelos CPU e CUDA tiveram Brier muito próximo, ver [comparação](data/cpu_gpu_ml.csv). XGBoost treino GPU confirmado; inferência pode transferir dados ao host. Tempo de rodada ML mista 242 s versus subconjunto CPU 74 s: cargas diferentes, **não** speedup controlado de treino. Avisos de convergência MLP registrados.

## 4. Anomalias

Isolation Forest: 21–3097, 3.077 escores, treino até 500 concursos prévios. Avaliação após observar o alvo; não previsão.
| Concurso | Escore |
| --- | --- |
| 2900 | 0.705243285133375 |
| 1300 | 0.6875953125645557 |
| 2052 | 0.6621928735026026 |
| 2508 | 0.6578539522970259 |
| 25 | 0.6484103713923806 |
![Anomalias](figures/anomaly.svg)

## 5. Otimização

Pesos cobertura (pares, trios, quadruplas, quíntuplas) = (1,2,1,1), seed 42. Universo completo de 60: 300 candidatos dentre 50.063.860, 10 jogos. Universo reduzido de 12: 300 de 924; pequeno de 8: 28 de 28 e 3 jogos. Objetivo não é probabilidade de sena.
| Universo | Método | Objetivo |
| --- | --- | --- |
| 60 | uniform | 756 |
| 60 | greedy | 760 |
| 60 | genetic | 760 |
| 60 | anneal | 760 |
| 60 | milp | 760 |
| 12 | uniform | 514 |
| 12 | greedy | 598 |
| 12 | genetic | 619 |
| 12 | anneal | 598 |
| 12 | milp | 626 |
| 8 | uniform | 156 |
| 8 | greedy | 184 |
| 8 | genetic | 184 |
| 8 | anneal | 184 |
| 8 | exact | 184 |
MILP 60: ótimo, limite 760, gap 0; 12: objetivo 626, limite 668, gap 6,7093%, tempo limite 300 s, não ótimo certificado. Ganho sobre uniforme 21,79%, sobre genético 1,13%. Pequena instância: exato 184, heurísticas igualaram. A seleção de seis jogos está documentada separadamente, não é previsão.

![Otimização](figures/optimization-12.svg)

## 6. HPC

Mediana em segundos; tempo computacional não equivale a tempo fim-a-fim. CUDA inclui sincronização e cópia do histograma na região medida; inicialização do processo/contexto tem custo. OpenMP comparação direta com 2 workers. C/C++ compartilham núcleo nativo. Consulte [todos os tempos](data/hpc.csv).

| Máquina | Escala | Backend | Computacional s | Total s |
| --- | --- | --- | --- | --- |
| Stargate | 1M | python | 9.783388 | 9.783388 |
| Stargate | 1M | c | 0.078380 | 0.079991 |
| Stargate | 1M | cpp | 0.078411 | 0.079995 |
| Stargate | 1M | openmp | 0.044744 | 0.047669 |
| Stargate | 100M | c | 7.289809 | 7.291838 |
| Stargate | 100M | cpp | 7.304858 | 7.306498 |
| Stargate | 100M | openmp | 3.920833 | 3.922935 |
| Stargate | exact | c | 13.910887 | 13.913575 |
| Stargate | exact | cpp | 14.460443 | 14.462302 |
| Stargate | exact | openmp | 8.057810 | 8.059952 |
| MyHoneyBee | 1M | python | 3.533289 | 3.533289 |
| MyHoneyBee | 1M | c | 0.019067 | 0.019776 |
| MyHoneyBee | 1M | cpp | 0.018572 | 0.019086 |
| MyHoneyBee | 1M | openmp | 0.009795 | 0.010724 |
| MyHoneyBee | 1M | cuda | 0.001983 | 0.191843 |
| MyHoneyBee | 100M | c | 1.948694 | 1.949553 |
| MyHoneyBee | 100M | cpp | 1.881387 | 1.882187 |
| MyHoneyBee | 100M | openmp | 1.024478 | 1.025278 |
| MyHoneyBee | 100M | cuda | 0.025482 | 0.201681 |
| MyHoneyBee | exact | c | 5.294276 | 5.295162 |
| MyHoneyBee | exact | cpp | 5.311331 | 5.312066 |
| MyHoneyBee | exact | openmp | 2.064318 | 2.065187 |
| MyHoneyBee | exact | cuda | 0.073701 | 0.240308 |
![Benchmark](figures/hpc-wall.svg)

100M: RTX 4050 ≈3,92 bilhões de simulações/s na região computacional; 76,47× sobre C local nessa região, 36,15× sobre C Stargate fim-a-fim. A um milhão, CUDA é mais rápido na região medida, mas não no tempo total em relação ao C/OpenMP local. Comparação entre máquinas inclui hardware, SO e compiladores diferentes.

| Workers | Tempo s | Speedup | Eficiência % |
| --- | --- | --- | --- |
| 1 | 1.787147 | 1.000 | 100.00 |
| 2 | 0.973789 | 1.800 | 90.00 |
| 4 | 0.604145 | 2.953 | 73.83 |
| 8 | 0.398787 | 4.630 | 57.88 |
| 16 | 0.312175 | 5.745 | 35.91 |
![OpenMP](figures/openmp.svg)

Speedup usa o mesmo binário com um worker medido no respectivo benchmark; não reutilizar mediana de outro ensaio. Efeito de afinidade, topologia híbrida, temperatura, WSL e concorrência não isolado.

## 7. Validação matemática e Monte Carlo

N(k) = C(6,k) × C(54,6-k). Soma = 50.063.860. Histogramas exatos C, C++, OpenMP e CUDA coincidem com a teoria. Os 100M índices nativos com seed 42 produzem histogramas iguais; não são amostras independentes entre backends. O simulate Python usa outro protocolo (sha256-chunks-v2).

| Acertos | Enumeração exata | Nativo 100M | Simulate Python 1M |
| --- | --- | --- | --- |
| 0 | 25827165 | 51579088 | 515513 |
| 1 | 18975060 | 37910992 | 379547 |
| 2 | 4743765 | 9474701 | 94620 |
| 3 | 496080 | 991677 | 9849 |
| 4 | 21465 | 42902 | 463 |
| 5 | 324 | 639 | 8 |
| 6 | 1 | 1 | 0 |
Um acerto de sena em 100M, expectativa ~1,997; variação relativa é alta para eventos raros. Igualdade de histogramas não demonstra independência do RNG nem correção de todos os índices.

## 8. Conclusão e limitações

O núcleo científico e a aceleração CUDA foram fisicamente validados, sem evidência de vantagem preditiva. Rejeição estatística global não implica previsibilidade, fraude ou lucro. MILP resolve cobertura, não previsão. Próximos passos: fonte oficial independente/XLSX, testes prospectivos pré-registrados, estabilidade temporal e mudanças, MPI/multinó, tempos de treino comparáveis, avaliação econômica condicionada a dados validados, dashboard/Cloudflare com autenticação. Não é release estável, não altera serviços. Os arquivos de dados e logs integrais contêm informações de ambiente e caminhos locais: revisar antes de publicação pública.
