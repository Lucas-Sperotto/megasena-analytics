# Proposta científica v2 — investigar informação preditiva de forma confirmatória

Complementa a seção 12 do prompt de auditoria e o `docs/PREDICTABILITY.md` do projeto. Todos os números citados foram calculados pela auditoria sobre a base congelada de 3.097 concursos, cujo digest coincide com o do manifesto. **Esta proposta não promete nem sugere vantagem preditiva.** O resultado mais provável, que deve ser aceito de antemão, é negativo.

---

## 1. Perguntas e hipóteses

| Hipótese | Enunciado | Estatística primária |
| --- | --- | --- |
| H0 | Concursos independentes, uniformes nas C(60,6) combinações | — |
| H1-M (marginal estável) | Existe w ∈ ℝ⁶⁰₊ fixo tal que S_t ~ q_w | Razão de verossimilhança conjunta e e-processo |
| H1-R (regimes) | w muda em pontos desconhecidos | Varredura de ponto de mudança calibrada por permutação |
| H1-S (serial) | A distribuição de S_t depende de S_{t−1}, … | Testes por martingal com preditores seriais pré-especificados |

**Regra de ouro:** os 3.097 concursos já analisados são **exploratórios**. Nenhuma confirmação pode vir deles.

---

## 2. O modelo conjunto q(S)

### 2.1 Definição e normalização — [FATO]

q_w(S) = ∏_{i∈S} wᵢ / e₆(w), com S ⊂ {1,…,60}, |S| = 6 e e₆ o sexto polinômio simétrico elementar.

**Normalização.** Σ_{|S|=6} ∏_{i∈S} wᵢ = e₆(w), por definição de e₆. ∎ Verificado numericamente por enumeração completa com N = 12 (924 subconjuntos, erro relativo de 1,6×10⁻¹⁵) e N = 20 (38.760 subconjuntos, 6,7×10⁻¹⁵). Pesos iguais recuperam a distribuição uniforme. Os pesos são identificáveis só a menos de escala, o que deixa 59 graus de liberdade.

### 2.2 Interpretação e relação com as marginais

- É a **amostragem de Poisson condicional**, também chamada distribuição hipergeométrica não central multivariada de Fisher com uma bola por cor (Hájek, 1964; Chen, Dempster & Liu, 1994). É a **distribuição de máxima entropia** sobre 6-subconjuntos com marginais dadas, ou seja, a família exponencial com estatística suficiente igual ao vetor de indicadores.
- Marginal: πᵢ = wᵢ·e₅(w₋ᵢ)/e₆(w), com Σπᵢ = 6 (verificado: 5,999999999999998). A relação **não** é proporcional: com pesos aleatórios em [0,5; 2], a diferença máxima entre πᵢ e 6wᵢ/Σw foi de 0,0076, embora a correlação fosse 0,9996.
- Perto do uniforme, com θ = log w: πᵢ − 0,1 ≈ 0,0915254·(θᵢ − θ̄), e 0,0915254 = Var − Cov dos indicadores.
- **Limitação essencial:** a família captura apenas desvios marginais. Interações entre pares além das induzidas pela seleção sem reposição exigem termos adicionais (por exemplo, θ_ij·1ᵢ1ⱼ), com normalização mais cara.
- **Diferença em relação à amostragem ponderada sucessiva** (Wallenius, usada nas estratégias `frequency`, `recent` e `overdue`): naquele modelo, P(S) soma sobre as 6! ordens de extração e não tem a forma de produto. São famílias distintas, que coincidem apenas sob pesos iguais.

### 2.3 Complexidade computacional

| Operação | Custo |
| --- | --- |
| e₀…e₆ por programação dinâmica | O(N·k) = 360 multiplicações e somas |
| Todas as marginais | O(N·k) por item via e_j(w₋ᵢ) = e_j − wᵢ·e_{j−1}(w₋ᵢ), O(N²k) no total (desprezível) |
| Amostragem exata | O(N·k) por sorteio: inclusão sequencial com probabilidade wᵢ·E_{i+1,r−1}/E_{i,r} (implementada e validada: desvio máximo de 0,0018 nas marginais com 200 mil amostras) |
| Ajuste por máxima verossimilhança | Iterações de escalonamento wᵢ ← wᵢ(fᵢ/πᵢ)^0,9; convergiu em 16 iterações com erro de 9×10⁻¹⁵ |

**Estabilidade numérica.** Com pesos de ordem 1, e₆ cabe em ponto flutuante. Para pesos extremos, trabalhar em escala logarítmica ou normalizar por max(w).

### 2.4 Resultados na base congelada (exploratórios)

| Grandeza | Valor |
| --- | --- |
| Razão de verossimilhança 2(ℓ_q̂ − ℓ_u), assintoticamente χ²₅₉ sob H0 | 93,63, p = 0,00275 |
| Intervalo dos pesos ajustados | [0,795; 1,201] |
| KL(q̂‖u) dentro da amostra | 0,0151 nat por concurso; o esperado sob H0 por sobreajuste é cerca de 59/(2n) = 0,0095 |
| KL "oráculo" sob o efeito não ruidoso (Σd² = 10⁻³) | 0,0055 nat por concurso |
| Razão q/u do melhor jogo possível | 1,93 dentro da amostra; 1,28 com encolhimento λ = 0,364 |

Interpretação da última linha: **mesmo que o desvio fosse real e persistente**, o melhor jogo teria chance de sena da ordem de 1 em 39 milhões, contra 1 em 50 milhões. O valor esperado continuaria fortemente negativo, porque só uma fração da arrecadação vira prêmio.

---

## 3. Encolhimento, hierarquia e regularização para o uniforme

1. **Encolhimento no parâmetro natural:** θ_λ = λ·θ̂, com λ escolhido por validação temporal interna ou por Bayes empírico. Com sinal s = Σd² e ruído σ² = 60·0,09/n, λ* ≈ s/(s+σ²) ≈ 0,36 para n = 3.097.
2. **Modelo hierárquico:** θᵢ ~ N(0, τ²) com τ² estimado; a média a posteriori é um encolhimento adaptativo. Implementável por aproximação de Laplace ou por MCMC com a verossimilhança exata (via e₆).
3. **Mistura com o uniforme:** q_mix = (1−α)u + α·q. Garante log(q_mix/u) ≥ log(1−α) por concurso, o que limita a perda do e-processo sob H0.

---

## 4. Mudanças de regime e dependência temporal

- **Pontos de mudança:** varredura do máximo da estatística de homogeneidade dos 60 marginais, com calibração por permutação (a da auditoria deu p ≈ 0,051, com máximo no concurso 1751). Alternativas: detecção bayesiana online de pontos de mudança (BOCPD) com verossimilhança q_w, ou PELT com penalidade calibrada.
- **θ variando no tempo:** passeio aleatório θ_t = θ_{t−1} + η_t, com filtro aproximado (Laplace ou filtro de partículas). A variância de η é o parâmetro a testar.
- **Dependência não linear e serial:** só como preditores pré-especificados dentro do e-processo (por exemplo, "repetição do concurso anterior" ou "atraso"). Informação mútua estimada por permutação, nunca por varredura livre de atributos.
- **Teste por martingal (contribuição da auditoria):** para qualquer preditor previsível pₜ com Σpₜᵢ = 6, z = Σcₜ/√ΣVₜ, com cₜ = (1/60)Σ(pₜᵢ−0,1)(yₜᵢ−0,1) e Vₜ = (0,0915254/3600)Σ(pₜᵢ−0,1)². Na base congelada: Bayes z = 1,51, logística 0,30, forest −0,19, MLP 1,33, ensemble 0,92. Nenhum significativo.

---

## 5. Validação temporal aninhada (só sobre o histórico)

1. Laço externo: blocos cronológicos (por exemplo, 5 blocos de cerca de 600 concursos), avaliados uma única vez.
2. Laço interno: hiperparâmetros (λ, τ², janela) escolhidos só com dados anteriores ao bloco externo.
3. Métrica: log-verossimilhança conjunta log q_t(S_t) − log u(S_t), que é a regra de pontuação estritamente própria para a distribuição conjunta. Brier e log loss marginais ficam como métricas secundárias.
4. Saída: escolha **de um único** modelo principal e dos seus hiperparâmetros, congelados antes da fase prospectiva.

---

## 6. Fase prospectiva: e-processo pré-registrado

### 6.1 Estatística

M_T = ∏_{t≤T} q_t(S_t)/u(S_t), com q_t determinada antes do concurso t e normalizada. Sob H0, E[q_t(S_t)/u(S_t) | passado] = Σ_S q_t(S) = 1. Logo M_T é um martingal não negativo, e pela desigualdade de Ville P(sup_T M_T ≥ 20) ≤ 0,05, **válido com parada opcional**. Rejeitar H0 se M_T ≥ 20. Para vários modelos, usar a média de e-processos com pesos fixados antes (que também é e-processo); nunca o máximo.

### 6.2 Poder: simulação honesta (`eprocess_honest.py`)

Em cada trajetória sorteia-se uma direção verdadeira aleatória para os desvios, com Σd² fixado; simulam-se 3.097 concursos passados e T concursos futuros da mesma verdade; o preditor é o encolhimento pré-especificado λ_t = s/(s+5,4/n_t), atualizado a cada concurso.

| Cenário | T = 200 | 500 | 1.000 | 2.000 | 4.000 | 6.000 | Mediana |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Efeito pontual (Σd² = 1,0×10⁻³) | 0,7% | 13% | 44% | 82% | 97% | 100% | cerca de 1.135 concursos |
| Limite inferior do IC (Σd² = 2,3×10⁻⁴) | 0% | 0,3% | 4% | 12% | 20% | 26% | não alcançada |
| H0 (1.500 trajetórias) | — | 0,3% | 1,4% | 2,9% | — | — | (≤ 5% garantido) |

**Conclusões. [INFERÊNCIA]**
- (a) O horizonte de 200 concursos é inútil: poder de cerca de 1%.
- (b) No ritmo atual de cerca de 150 concursos por ano, o horizonte informativo é de **7 a 13 anos** sob o efeito pontual, e talvez nunca, se o efeito for menor ou não estacionário.
- (c) O desenho deve ser **aberto e sequencial**, com relatórios periódicos de log M_T, e futilidade declarada como decisão administrativa (por exemplo, encerrar se log M_T < −3 após 2.000 concursos). A futilidade não afeta a validade do teste.

### 6.3 Conteúdo do pré-registro

Hipóteses; modelo único (família q, λ_t, janela, regra de atualização); commit do código e hash do ambiente (lockfile); digest do snapshot; primeiro concurso avaliado; regra de parada; tratamento de concursos especiais (Mega da Virada) e de mudanças de regra do jogo; política de dados ausentes (concurso sem previsão registrada a tempo conta com fator 1, sem substituição posterior); plano de relatório, incluindo o resultado negativo.

### 6.4 Compromisso temporal verificável

1. Antes do fechamento das apostas de cada concurso, gerar o arquivo da previsão (os 60 pesos) e calcular o SHA-256.
2. Carimbar o hash com RFC 3161 (TSA independente) **e** OpenTimestamps.
3. Publicar o hash num depósito externo imutável (por exemplo, versão no Zenodo ou commit assinado com push registrado no servidor).
4. Avaliar só depois do sorteio, com um script que verifica carimbo, hash e horário.

As datas de autor e de commit do Git **não** servem como evidência temporal, porque podem ser definidas livremente pelo cliente.

---

## 7. Validação prospectiva independente

- Um segundo pesquisador executa o mesmo protocolo a partir do pré-registro, sem acesso ao código privado.
- Fonte de dados: XLSX oficial da CAIXA, conferido por digest contra a API e contra uma segunda compilação.
- Publicar todos os fatores q_t(S_t)/u(S_t) e o caminho de log M_T.

---

## 8. Somente se houver evidência prospectiva

Estudar decisão de carteira sob q̂ (por exemplo, maximizar P(≥4) sob q̂ com restrição de diversidade) **comparando** com carteiras uniformes de mesmo tamanho, com custo e prêmios oficiais. Lembrar que:
- (i) com prêmios fixos, o valor esperado só muda pela probabilidade dos jogos;
- (ii) num sistema parimutuel, a popularidade das combinações afeta o rateio, e isso exige dados de escolhas dos apostadores;
- (iii) nenhuma recomendação de aposta deve ser publicada.

---

## 9. O que **não** fazer

- Não aumentar o número de simulações nem a complexidade das redes como "solução": o limite é informacional, porque o ganho máximo de um oráculo é de cerca de 0,02% de Brier.
- Não escolher modelos, janelas ou agrupamentos depois de ver dados de teste.
- Não reutilizar o histórico já analisado como confirmação.
- Não interpretar a rejeição da uniformidade como fraude, viés físico ou lucro.

---

## 10. Cronograma sugerido

| Etapa | Duração | Entregável |
| --- | --- | --- |
| Validação da fonte oficial e lockfiles | 2 semanas | Digest oficial igual ao da base; ambiente congelado |
| Implementação de q(S), testes e validação aninhada | 4 semanas | Módulo com testes de normalização e amostragem |
| Análises exploratórias v1.1 (sensibilidade, regimes, poder) | 3 semanas | Relatório rotulado como exploratório |
| Pré-registro e infraestrutura de carimbo | 2 semanas | Pré-registro público com DOI |
| Fase prospectiva | aberta (anos) | Relatórios trimestrais de log M_T |

## Referências

Hájek, J. (1964) *Ann. Math. Statist.* 35:1491–1523. Chen, X.-H., Dempster, A. P., Liu, J. S. (1994) *Biometrika* 81:457–469. Ville, J. (1939) *Étude critique de la notion de collectif*. Vovk, V., Wang, R. (2021) *Ann. Statist.* 49(3). Ramdas, A., Grünwald, P., Vovk, V., Shafer, G. (2023) *Statistical Science* 38:576–601. Dawid, A. P. (1984) *JRSS A* 147:278–292. Gneiting, T., Raftery, A. E. (2007) *JASA* 102:359–378. Benjamini, Y., Yekutieli, D. (2001) *Ann. Statist.* 29:1165–1188.
