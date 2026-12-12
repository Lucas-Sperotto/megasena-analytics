# Carteira experimental — registro de 12/12/2026

Preserva os seis jogos apresentados ao autor após a rodada avançada. Eles são um subconjunto da solução MILP de 10 jogos, universo 60, 300 candidatos, seed 42, pesos (1,2,1,1), objetivo 760 e gap zero. A escolha histórica priorizou cobertura e diversificação; não é uma previsão nem prova de ótimo global para seis jogos. O conjunto original está em [milp_pool.csv](data/milp_pool.csv).

| Jogo | Dezenas |
| --- | --- |
| 1 | 01 — 07 — 42 — 43 — 49 — 54 |
| 2 | 02 — 11 — 12 — 42 — 47 — 56 |
| 3 | 05 — 09 — 25 — 31 — 50 — 57 |
| 4 | 10 — 27 — 32 — 39 — 40 — 51 |
| 5 | 13 — 21 — 22 — 23 — 52 — 53 |
| 6 | 33 — 35 — 37 — 45 — 51 — 57 |

Verificação independente: 6 jogos válidos e distintos, 33 dezenas distintas, maior interseção entre jogos = 1, 90 pares, 120 trios, 90 quadruplas e 36 quíntuplas diferentes. Enumeração da união dos eventos por construção combinatória, sem dupla contagem:

| Evento | Resultados favoráveis | Probabilidade % |
| --- | --- | --- |
| >=4 | 130740 | 0.261146464 |
| >=5 | 1950 | 0.003895025 |
| 6 | 6 | 0.000011984693 |

Denominador 50.063.860 sorteios equiprováveis. Chance da sena 6/50.063.860 (aproximadamente 1 em 8.343.977). Seis jogos distintos quaisquer têm a mesma chance de sena sob H0; cobertura muda a sobreposição dos eventos de quadra/quina, não a distribuição do sorteio. Não afirmar aumento de retorno, lucro ou vantagem preditiva. O software não realiza apostas reais. Este documento é registro científico retrospectivo; não inclui resultados de concurso posterior à base congelada.
