# Revisão Bibliográfica Sistemática e Investigação Teórica — Mega-Sena Analytics

**Autor da Solicitação / Projeto:** Lucas Kriesel Sperotto (`https://github.com/Lucas-Sperotto/megasena-analytics`)  
**Data da Investigação:** 12 de dezembro de 2026  
**Natureza da Revisão:** Revisão de Escopo (*Scoping Review*) com elementos de revisão sistemática, mapeamento bibliográfico e fundamentação matemática/estatística.

---

## 1. Sumário Executivo

Esta investigação estabelece a fundamentação científica, matemática, estatística e computacional para elevar o projeto **Mega-Sena Analytics** ao padrão de uma plataforma de pesquisa reproduzível e publicável. A pergunta central — *se existe informação estatística, temporal, física ou estrutural em sequências históricas de sorteios de loteria capaz de melhorar, de forma estatisticamente significativa, reproduzível e prospectivamente verificável, a estimativa probabilística de sorteios futuros* — é respondida sob duas frentes complementares:

1. **Limites Teóricos e Empíricos da Previsibilidade:** Sob a hipótese de sorteios físicos bem misturados, sem reposição e independentes entre concursos, o processo estocástico possui entropia máxima $H(U) = \log_2 \binom{60}{6} \approx 25{,}577$ bits por concurso, e nenhuma função dos resultados passados pode reduzir a entropia condicional $H(S_t \mid S_{1:t-1})$. Os resultados preliminares do projeto (9 modelos de Aprendizado de Máquina com desempenho inferior ao modelo uniforme e ausência de dependência serial) são **plenamente consistentes** com a literatura de teoria da informação, *No-Free-Lunch Theorems* (Wolpert, 1996) e sobreajuste de *backtesting* (Bailey et al., 2017).
2. **Interpretação Crítica da Rejeição de Uniformidade ($p_{\text{Holm}} \approx 0{,}01032$ em $N = 3.097$ concursos):** Rejeitar a hipótese nula global de uniformidade em dados históricos **não implica capacidade preditiva prospectiva**. Na literatura de auditoria de loterias e inferência estatística, desvios marginais significativos podem decorrer de: (i) não estacionariedade estrutural (trocas de globos, conjuntos de bolas ou procedimentos operacionais ao longo de décadas); (ii) vieses físicos minúsculos cuja magnitude de efeito (*effect size*) é insuficiente para superar a variância de estimação fora da amostra; ou (iii) dependência negativa estrutural intraconcurso mal modelada em testes multinomiais padrão.
3. **Arquitetura Científica Recomendada (v2):** Para testar rigorosamente qualquer desvio residual sem incorrer em *data snooping*, a literatura aponta para a combinação de: (a) **Modelagem Probabilística Conjunta via Distribuição Bernoulli Condicional** ($q(S) \propto \prod_{i \in S} w_i / e_6(w)$, Chen, Dempster & Liu, 1994), regularizada em direção à uniforme via *shrinkage* bayesiano; (b) **Validação Prospectiva Anytime-Valid via E-Processes e Martingais de Razão de Verossimilhança** ($E_t = \prod_{i=1}^t q_i(S_i)/u(S_i)$, Ramdas et al., 2023; Grünwald, de Heide & Koolen, 2024; Shafer, 2021); (c) **Otimização Combinatória** estritamente separada da previsão (Gordon, Kuperberg & Patashnik, 1995; Li & van Rees, 2002); e (d) **Computação de Alto Desempenho** baseada em geradores baseados em contador (*Philox/Random123*, Salmon et al., 2011) auditados por *TestU01* (L'Ecuyer & Simard, 2007).

---

## 2. Metodologia de Busca e Transparência

### 2.1 Escopo e Bases Consultadas
A busca bibliográfica foi conduzida em **12 de dezembro de 2026**, utilizando recuperação web indexada sobre metadados abertos e repositórios científicos públicos, incluindo: **arXiv**, **Project Euclid**, **Semantic Scholar**, **OpenAlex**, **PubMed Central (PMC)**, **SciELO**, **DBLP**, **ResearchGate** (apenas para metadados/resumos), **Repositórios Universitários** (e.g., University of Washington, IMPA/ALEA, University of Twente, WMU ScholarWorks, Université de Montréal) e **Crossref/DOI**.

*Declaração de Transparência sobre Bases Fechadas e Repositório:* Não houve acesso direto a textos integrais pagos em bases restritas (Scopus, Web of Science, ScienceDirect, Wiley, Taylor & Francis, JSTOR), exceto quando versões legais em acesso aberto (arXiv, repositórios institucionais ou *open access* do periódico) estavam disponíveis. Além disso, a leitura automatizada direta dos arquivos do repositório `github.com/Lucas-Sperotto/megasena-analytics` foi bloqueada por restrição de política de rede do ambiente (`PERMISSION_DENIED`). Portanto, a análise crítica dos resultados preliminares do projeto baseia-se integralmente nas métricas, arquivos e arquitetura fornecidos pelo autor na solicitação.

### 2.2 Critérios de Inclusão, Exclusão e Classificação
- **Inclusão:** Artigos revisados por pares, livros de referência, *preprints* técnicos de autores consolidados (arXiv) e estudos empíricos sobre auditoria de loterias, distribuições sobre subconjuntos, testes sequenciais (*e-values*), otimização combinatória e HPC.
- **Exclusão:** Materiais comerciais de apostas, blogs não científicos, trabalhos sem verificação mínima de autoria/publicação ou alegações de previsão sem validação fora da amostra.
- **Classificação:** **P0** (Leitura indispensável), **P1** (Alta relevância), **P2** (Complementar), **P3** (Contextualização).

As strings de busca completas encontram-se registradas em `STRINGS_DE_BUSCA.md`. Por se tratar de uma revisão de escopo com busca iterativa e *snowballing*, não são fabricadas contagens numéricas de fluxo PRISMA.

---

## 3. Fundamentação Teórica por Eixo

### Eixo A — Fundamentos Matemáticos e Aleatoriedade
Um sorteio da Mega-Sena consiste na seleção de um subconjunto $S_t \subset \{1, \dots, 60\}$ com $|S_t| = 6$, pertencente ao espaço amostral $\Omega_{60,6}$ de cardinalidade:
$$|\Omega_{60,6}| = \binom{60}{6} = 50.063.860$$

É fundamental distinguir quatro conceitos frequentemente confundidos na literatura aplicada:
1. **Aleatoriedade Matemática (Probabilística):** Modelada em um espaço de probabilidade $(\Omega, \mathcal{F}, \mathbb{P})$. Sob a hipótese nula ideal ($H_0$), a sequência $\{S_t\}_{t \ge 1}$ é independente e identicamente distribuída (i.i.d.) com medida uniforme $u(S) = 1/\binom{60}{6}$.
2. **Determinismo e Caos Determinístico:** Fisicamente, a trajetória das 60 bolas em um globo giratório obedece às leis da mecânica clássica (determinismo). Contudo, devido à sensibilidade exponencial às condições iniciais (expoentes de Lyapunov positivos), colisões múltiplas e turbulência do ar, o sistema é caótico.
3. **Imprevisibilidade Prática:** Mesmo sendo fisicamente determinístico, a incerteza microscópica nas condições iniciais amplifica-se mais rápido do que a capacidade de medição, tornando a distribuição condicional futura indistinguível da distribuição uniforme em escalas de tempo macroscópicas.
4. **Ausência de Informação Observável:** Em teoria da informação, se a informação mútua $I(S_t; S_{1:t-1}) = H(S_t) - H(S_t \mid S_{1:t-1}) = 0$, nenhum algoritmo — independentemente da sua complexidade — pode extrair poder preditivo do histórico. Em termos de complexidade de Kolmogorov, uma sequência verdadeiramente aleatória é incompressível.

### Eixo B — Auditoria Estatística de Loterias Reais
Estudos empíricos rigorosos sobre loterias 6/49 e 6/60 (e.g., Joe, 1993; Stern & Cover, 1989) demonstram consistentemente que, quando auditadas sob hipóteses corretas, as loterias nacionais modernas raramente apresentam desvios exploráveis.
- **Metadados da Mega-Sena (CAIXA):** Embora a Caixa Econômica Federal publique os resultados históricos dos concursos, **não existem metadados públicos, estruturados e granulares** (em formato aberto e auditável) sobre: massa individual de cada bola em cada concurso, desgaste físico, datas exatas de substituição dos conjuntos de bolas, manutenção preventiva dos globos ou histórico completo de calibração.
- **Implicação Científica:** Sem covariáveis físicas ou de equipamento, qualquer rejeição estatística em dados históricos ($N = 3.097$) permanece uma observação puramente fenomenológica. Atribuir um desvio marginal ($p_{\text{Holm}} \approx 0{,}01032$) a um viés físico persistente é uma **hipótese especulativa**, não um resultado demonstrado.

### Eixo C — Inferência Estatística Avançada
Em um sorteio 6/60 sem reposição, defina os indicadores binários $X_{t,i} = \mathbb{I}(i \in S_t)$ para $i \in \{1, \dots, 60\}$. Como $\sum_{i=1}^{60} X_{t,i} = 6$, as variáveis $X_{t,i}$ e $X_{t,j}$ ($i \neq j$) **não são independentes**; elas exibem **dependência negativa estrutural** (associação negativa):
$$\text{Cov}(X_{t,i}, X_{t,j}) = \frac{6 \cdot 5}{60 \cdot 59} - \left(\frac{6}{60}\right)^2 = -\frac{9}{5900} < 0$$

- **Correção da Estatística de Pearson (Joe, 1993):** Aplicar o teste $\chi^2$ multinomial padrão diretamente às frequências $N_i = \sum_{t=1}^T X_{t,i}$ sem corrigir pela amostragem sem reposição subestima a variância correta ou distorce a distribuição nula. A estatística de Pearson ajustada para amostragem sem reposição (conhecida na literatura de loterias via Joe, 1993) incorpora o fator de correção de população finita $\frac{M-1}{M-k}$:
$$Q_{\text{adj}} = \frac{M - 1}{M - k} \sum_{i=1}^M \frac{(N_i - E_i)^2}{E_i}, \quad \text{onde } M = 60, \, k = 6, \, E_i = \frac{kT}{M}$$
Sob $H_0$, $Q_{\text{adj}} \xrightarrow{d} \chi^2_{M-1}$. Note que $\frac{59}{54} \approx 1{,}0926$, o que aumenta a estatística de teste em quase 9,3% em relação ao $\chi^2$ ingênuo.
- **Múltiplas Comparações:** O controle da taxa de erro familiar (FWER) via Holm (1979) é válido sob dependência arbitrária, enquanto Benjamini & Hochberg (1995) controla a taxa de falsas descobertas (FDR) sob independência ou dependência positiva (PRDS). Como os indicadores de loteria têm dependência negativa, testes simultâneos por dezena exigem cautela (Holm ou Benjamini–Yekutieli, 2001, ou testes globais exatos/Monte Carlo).
- **Distinção de Regimes:** Para distinguir um viés persistente de uma mudança de regime histórica (e.g., troca de equipamento no concurso $t^*$), são necessários testes de pontos de mudança (*change-point detection*) e análise de estabilidade temporal em janelas disjuntas.

### Eixo D — Modelagem Probabilística Conjunta (Prioridade Elevada)
A distribuição proposta no projeto:
$$q(S \mid \mathbf{w}) = \frac{\prod_{i \in S} w_i}{e_k(\mathbf{w})}, \quad S \subset \{1, \dots, 60\}, \, |S| = k = 6, \, w_i > 0$$
onde $e_k(\mathbf{w}) = \sum_{|A|=k} \prod_{i \in A} w_i$ é o $k$-ésimo polinômio simétrico elementar, é formalmente conhecida na literatura estatística como **Distribuição Bernoulli Condicional** (*Conditional Bernoulli* — CB), ou **Amostragem de Poisson Condicional / Rejeitiva / de Máxima Entropia** (*Conditional Poisson Sampling* / *Maximum Entropy Sampling*, Chen, Dempster & Liu, 1994; Chen & Liu, 1997).

1. **Fundamentação Teórica:** Se $Z_1, \dots, Z_{60}$ são variáveis Bernoulli independentes com probabilidades $p_i = \frac{w_i}{1+w_i}$, então a distribuição conjunta de $(Z_1, \dots, Z_{60})$ condicionada a $\sum_{i=1}^{60} Z_i = 6$ é exatamente $q(S \mid \mathbf{w})$. Entre todas as distribuições sobre subconjuntos de tamanho 6 com probabilidades marginais de inclusão fixas $\pi_i = \mathbb{P}(i \in S)$, a distribuição CB é a **única que maximiza a entropia de Shannon** (Chen et al., 1994).
2. **Distinção Crítica entre Distribuições Não Centrais (Fog, 2008):**
   - **Hipergeométrica Não Central de Fisher:** Corresponde exatamente ao mecanismo da distribuição CB (amostragem independente condicionada ao total fixo, ou seja, **conjuntos não ordenados**).
   - **Hipergeométrica Não Central de Wallenius:** Corresponde à amostragem sequencial sem reposição onde, a cada passo, a probabilidade de retirar a bola $i$ é proporcional ao seu peso $w_i$ dividido pela soma dos pesos das bolas restantes (**processo sequencial/ordenado** marginalizado para conjuntos).
   - **Modelo Plackett–Luce:** Define uma distribuição sobre **permutações (sequências ordenadas)** de bolas sorteadas. Marginalizar Plackett–Luce sobre todas as $6! = 720$ ordens produz a distribuição de Wallenius, **não** a de Fisher/CB.
3. **Cálculo Eficiente e Gradientes:** O polinômio $e_k(\mathbf{w})$ e todas as probabilidades marginais $\pi_i$ e conjuntas de segunda ordem $\pi_{ij}$ podem ser calculados exatamente em tempo $O(Mk)$ (para $M=60, k=6$, apenas $\sim 360$ operações!) via programação dinâmica estável em log-espaço (Chen & Liu, 1997):
   $$e_j(w_1, \dots, w_m) = e_j(w_1, \dots, w_{m-1}) + w_m e_{j-1}(w_1, \dots, w_{m-1})$$
   Além disso, parametrizando $w_i = \exp(\theta_i)$, a log-verossimilhança $\ell(\boldsymbol{\theta}) = \sum_{t=1}^T \left( \sum_{i \in S_t} \theta_i - \log e_6(e^{\boldsymbol{\theta}}) \right)$ é **estritamente côncava** (a menos de uma constante aditiva em $\boldsymbol{\theta}$, pois $q$ é invariante sob multiplicação de $\mathbf{w}$ por escalar positivo, exigindo a restrição de identificabilidade $\sum_{i=1}^{60} \theta_i = 0$). Seu gradiente possui forma fechada elegante:
   $$\frac{\partial \ell(\boldsymbol{\theta})}{\partial \theta_i} = N_i - T \cdot \pi_i(\boldsymbol{\theta}), \quad \text{onde } \pi_i(\boldsymbol{\theta}) = \frac{w_i \, e_5(\mathbf{w}_{-i})}{e_6(\mathbf{w})}$$
4. **Limitações e Alternativas:** O modelo CB captura apenas efeitos principais (pesos individuais $w_i$) e a dependência negativa induzida pela restrição de cardinalidade $|S|=6$ (propriedade de associação negativa e concentração de medida estudada por Adamczak & Polaczyk, 2023). Para capturar interações entre pares de dezenas, modelos baseados em energia (campos aleatórios de Markov sobre o cubo discreto) ou *Determinantal Point Processes* (DPPs) seriam necessários, mas introduziriam $\binom{60}{2} = 1.770$ parâmetros adicionais — inviável sem regularização extrema em $T = 3.097$.

### Eixo E — Estatística Bayesiana e Regularização
Dada a alta razão ruído/sinal esperada em loterias, a estimação por máxima verossimilhança (MLE) dos 59 graus de liberdade de $\boldsymbol{\theta}$ sobreajusta o ruído amostral.
- **Regularização em Direção à Uniforme:** Impor uma priori gaussiana centrada em zero, $\theta_i \sim \mathcal{N}(0, \tau^2)$, equivale à penalização $L_2$ (*ridge*):
  $$\ell_{\text{pen}}(\boldsymbol{\theta}) = \ell(\boldsymbol{\theta}) - \frac{\lambda}{2} \sum_{i=1}^{60} \theta_i^2, \quad \lambda = \frac{1}{\tau^2}$$
  Quando $\lambda \to \infty$, $\hat{\boldsymbol{\theta}} \to \mathbf{0}$ e $q(S \mid \hat{\boldsymbol{\theta}}) \to u(S)$.
- **Fatores de Bayes (Kass & Raftery, 1995):** A comparação entre $H_0: \boldsymbol{\theta} = \mathbf{0}$ e $H_1: \boldsymbol{\theta} \sim \mathcal{N}(\mathbf{0}, \tau^2 I)$ via Fator de Bayes $BF_{10}$ penaliza automaticamente a complexidade dos 59 parâmetros (efeito *Occam's razor*), frequentemente favorecendo $H_0$ mesmo quando um teste frequentista marginal apresenta $p \approx 0{,}01$.

### Eixo F — Aprendizado de Máquina e Limites da Previsão
Os resultados preliminares do projeto (todos os 9 modelos de ML abaixo do modelo uniforme) confirmam a teoria:
- **No-Free-Lunch (Wolpert, 1996):** Sem estrutura geradora explorável nos dados, nenhum algoritmo de aprendizado supera o preditor ótimo de Bayes (neste caso, a uniforme $u$).
- **Regras de Pontuação Estritamente Próprias (Gneiting & Raftery, 2007):** A avaliação de distribuições preditivas sobre $\Omega_{60,6}$ deve usar *strictly proper scoring rules*, em particular o *Logarithmic Score* $\log q_t(S_t)$. Qualquer modelo que desvie de $u$ quando $H_0$ é verdadeira sofre penalidade esperada estritamente positiva igual à divergência de Kullback–Leibler $D_{\text{KL}}(u \| q_t) > 0$.
- **Sobreajuste de Backtesting (Bailey et al., 2017):** A busca iterativa de arquiteturas, hiperparâmetros e janelas temporais em séries históricas gera *Probability of Backtest Overfitting* (PBO) elevada. Trabalhos na literatura cinzenta que alegam prever loterias usando LSTM, Random Forest ou redes neurais invariavelmente falham em: (i) comparar com a linha de base uniforme via *log-score*; (ii) evitar *data leakage*; ou (iii) validar prospectivamente.

### Eixo G — Validação Prospectiva e Testes Sequenciais (Prioridade Elevada)
Esta é a contribuição metodológica mais robusta disponível na estatística contemporânea para o **Mega-Sena Analytics**. Baseia-se na abordagem *prequential* (Dawid, 1984), em *Testing by Betting* (Shafer, 2021) e em *Safe Anytime-Valid Inference* (SAVI / *e-processes*, Ramdas et al., 2023; Grünwald, de Heide & Koolen, 2024).

Considere uma sequência prospectiva de concursos futuros $t = 1, 2, \dots$. Antes do sorteio $t$ ocorrer, o modelo (usando apenas informações $\mathcal{F}_{t-1}$ disponíveis até $t-1$) registra publicamente uma distribuição preditiva válida $q_t$ sobre $\Omega_{60,6}$ (tal que $\sum_{S \in \Omega_{60,6}} q_t(S) = 1$). Defina o ganho logarítmico e o processo cumulativo de riqueza:
$$g_t = \log \frac{q_t(S_t)}{u(S_t)}, \qquad E_t = \prod_{i=1}^t \frac{q_i(S_i)}{u(S_i)} = \exp\left(\sum_{i=1}^t g_i\right), \quad E_0 = 1$$

- **Validade como Martingal de Teste (E-Process):** Sob a hipótese nula $H_0$ de que $S_t \mid \mathcal{F}_{t-1} \sim u$:
  $$\mathbb{E}_{H_0}\left[\frac{q_t(S_t)}{u(S_t)} \,\middle|\, \mathcal{F}_{t-1}\right] = \sum_{S \in \Omega_{60,6}} u(S) \frac{q_t(S)}{u(S)} = \sum_{S \in \Omega_{60,6}} q_t(S) = 1$$
  Logo, $\{E_t\}_{t \ge 0}$ é um **martingal não negativo** com $E_0 = 1$ (um *test martingale* / *e-process* exato).
- **Desigualdade de Ville e Parada Opcional (*Optional Stopping*):** Para qualquer nível $\alpha \in (0,1)$ e qualquer tempo de parada $\tau$ (mesmo escolhido adaptativamente após observar os dados!), vale:
  $$\mathbb{P}_{H_0}\left(\exists t \ge 1 : E_t \ge \frac{1}{\alpha}\right) \le \alpha$$
  Isso elimina completamente o problema de *peeking* (olhar os resultados a cada concurso). Para $\alpha = 0{,}01$, basta observar $E_t \ge 100$ em qualquer instante futuro para rejeitar $H_0$ com garantia matemática exata.
- **Comparação de Múltiplos Modelos:** Se avaliarmos $K$ modelos distintos $\{q^{(1)}, \dots, q^{(K)}\}$, uma mistura convexa $E_t^{\text{mix}} = \sum_{j=1}^K \omega_j E_t^{(j)}$ (com $\omega_j \ge 0, \sum \omega_j = 1$) também é um *e-process* válido!
- **Poder Estatístico e Dimensionamento Amostral:** A taxa esperada de crescimento logarítmico sob uma alternativa verdadeira $p$ é $\mathbb{E}_p[g_t] = D_{\text{KL}}(p \| u) - D_{\text{KL}}(p \| q_t)$. Se o desvio real em relação à uniforme for minúsculo (e.g., $D_{\text{KL}}(p \| u) \approx 10^{-3}$ nats por concurso), atingir $E_t \ge 100$ ($\log E_t \ge 4{,}605$) exigiria em média $T \approx 4.605$ concursos (mais de 30 anos de sorteios!). Isso quantifica com precisão o limite de detectabilidade física.

### Eixo H — Otimização Combinatória de Carteiras
É imperativo separar **previsão** de **cobertura combinatória**:
- **Covering Designs e Lottery Designs:** Um *lottery design* $L(n, k, p, t)$ é uma coleção de blocos (bilhetes) de tamanho $k$ escolhidos dentre $n$ elementos tal que qualquer subconjunto sorteado de tamanho $p$ interseccione ao menos um bilhete em pelo menos $t$ elementos (Li & van Rees, 2002). Um *covering design* $C(n, k, t)$ garante que todo $t$-subconjunto esteja contido em ao menos um bilhete (Gordon, Kuperberg & Patashnik, 1995).
- **Bases Públicas:** O *La Jolla Covering Repository* (mantido por Daniel Gordon) fornece tabelas públicas de limites superiores e construções explícitas de $C(v, k, t)$.
- **O que a otimização faz (e não faz):** Minimizar a sobreposição entre bilhetes de uma carteira reduz a variância condicional e maximiza a probabilidade de obter *ao menos um* prêmio parcial (e.g., Quadra ou Quina), mas **não altera a linearidade da esperança**: o valor esperado do número de acertos de uma carteira de $B$ bilhetes sob $H_0$ é invariante à escolha dos bilhetes.

### Eixo I — Economia, Risco e Comportamento dos Apostadores
A literatura econômica de loterias (Stern & Cover, 1989; Cook & Clotfelter, 1993) demonstra uma distinção fundamental:
- A probabilidade de uma combinação $S$ ser sorteada é uniforme ($u(S)$), mas a probabilidade de outros apostadores escolherem $S$ é **fortemente não uniforme** (preferência por datas de nascimento $1\text{–}31$, padrões geométricos no volante, números "da sorte").
- Como a Mega-Sena opera em regime *pari-mutuel* (divisão de prêmio entre ganhadores), escolher combinações impopulares não aumenta a probabilidade de acertar, mas aumenta o **prêmio esperado condicionado ao acerto**. Contudo, sem dados públicos da CAIXA sobre a distribuição empírica das apostas realizadas (como existia na Lotto 6/49 canadense estudada por Stern & Cover, 1989), qualquer estimativa de valor esperado na Mega-Sena permanece sem base empírica direta.

### Eixo J — Computação de Alto Desempenho (HPC)
Para escalar simulações de $10^8$ a $10^{10}$ sorteios e enumerações de $50.063.860$ combinações em CPU (OpenMP) e GPU (CUDA / RTX 4050):
- **Geradores Baseados em Contador (CBRNG):** O algoritmo **Philox** (família *Random123*, Salmon et al., 2011) é o padrão-ouro para simulação Monte Carlo paralela em GPU/CPU. Por ser *stateless* (função bijetiva de uma chave e um contador), garante reprodutibilidade numérica exata independentemente do número de *threads* ou arquitetura (CPU vs. GPU), eliminando correlações entre *streams*.
- **Auditoria de PRNGs:** Qualquer gerador empregado nas simulações nulas deve passar pela bateria *BigCrush* do **TestU01** (L'Ecuyer & Simard, 2007).
- **Ranking/Unranking Combinatório:** A bijeção entre inteiros $r \in \{0, \dots, \binom{60}{6}-1\}$ e combinações $S \in \Omega_{60,6}$ (sistema numérico combinatorial / *combinadics*) permite paralelização trivial sem estado compartilhado.

---

## 4. Estado da Arte e 5. Trabalhos Relevantes

O mapeamento completo dos 20 trabalhos verificados, com metadados, DOIs, links de acesso aberto, resumo das contribuições e aplicação direta no software, encontra-se estruturado na tabela de prioridades (`REFERENCIAS_PRIORITARIAS.md`), na base BibTeX (`REFERENCIAS.bib`) e na matriz analítica (`MATRIZ_BIBLIOGRAFICA.csv`).

---

## 6. Discussão Crítica dos Resultados Preliminares

1. **Sobre $p_{\text{Holm}} \approx 0{,}01032$ em $N = 3.097$:** Este é o achado mais intrigante do projeto, mas exige escrutínio severo antes de qualquer conclusão:
   - O teste utilizou a estatística de Pearson ajustada pela dependência negativa (Joe, 1993) ou o teste multinomial padrão?
   - O desvio é estacionário ao longo dos 3.097 concursos ou concentrado em um subperíodo histórico específico (e.g., primeiros 1.000 concursos, antes de mudanças nos globos)?
   - Qual é o tamanho de efeito ($D_{\text{KL}}(\hat{p} \| u)$ ou distância de variação total)? Se o efeito for minúsculo, o modelo uniforme continuará vencendo fora da amostra (como já ocorreu com os 9 modelos de ML).
2. **Sobre os 9 modelos de ML inferiores à uniforme:** Este resultado **não é uma falha** do projeto — é uma evidência científica valiosa de que modelos flexíveis sobreajustam o ruído em processos de entropia quase máxima.
3. **Sobre a Otimização Combinatória e HPC:** Os ganhos de cobertura são matematicamente legítimos (propriedade geométrica/combinatória), mas devem ser apresentados estritamente como otimização de portfólio sob orçamento fixo, jamais como ganho preditivo.

---

## 7. Lacunas Científicas Identificadas

1. **Ausência de Modelo Probabilístico Conjunto Nativo:** Falta modelar $q(S \mid \boldsymbol{\theta})$ diretamente sobre $\Omega_{60,6}$ via Distribuição Bernoulli Condicional com regularização $L_2$/bayesiana.
2. **Ausência de Protocolo Prospectivo Anytime-Valid:** Falta um mecanismo de pré-registro criptográfico (hash SHA-256 antes do sorteio) acoplado a *e-processes* ($E_t$).
3. **Falta de Diagnóstico de Estacionariedade e Pontos de Mudança:** Necessidade de testar se a rejeição de uniformidade é homogênea no tempo.
4. **Falta de Metadados Físicos da CAIXA:** Limitação externa que impede inferência causal física.

---

## 8. Hipóteses de Pesquisa

- **$H_0$ (Nula Principal):** A sequência futura de sorteios $\{S_t\}$ segue a distribuição uniforme i.i.d. $u(S) = 1/\binom{60}{6}$.
- **$H_1$ (Viés Marginal Persistente):** Existe um vetor de pesos $\mathbf{w} \neq \mathbf{1}$ estacionário tal que a Distribuição Bernoulli Condicional regularizada $q_{\text{CB}}(S \mid \hat{\boldsymbol{\theta}}_{\lambda})$ atinge $\mathbb{E}[g_t] > 0$ prospectivamente.
- **$H_2$ (Não Estacionariedade / Mudança de Regime):** A rejeição histórica ($p_{\text{Holm}} \approx 0{,}01032$) decorre de um subperíodo passado e desaparece em janelas recentes.

---

## 9. Metodologias Recomendadas, 10. Algoritmos Candidatos e 11. Propostas de Experimentos

Detalhados integralmente com equações, pseudocódigos, complexidade computacional e critérios objetivos de sucesso no documento **`PROPOSTA_METODOLOGICA_V2.md`**.

---

## 12. Protocolo Prospectivo

Propõe-se o protocolo **PREG-E (Pré-Registro Criptográfico com E-Processes)**:
1. Antes do encerramento das apostas do concurso $t$, o pipeline gera o vetor de pesos $\hat{\boldsymbol{\theta}}_{t-1}$ e a função de probabilidade $q_t(S)$ (para o modelo CB regularizado e misturas).
2. Os parâmetros e o *timestamp* são versionados em repositório público (Git commit assinado / hash SHA-256).
3. Após a divulgação oficial do resultado $S_t$, calcula-se $g_t = \log(q_t(S_t)/u(S_t))$ e atualiza-se $E_t = E_{t-1} \cdot \exp(g_t)$.
4. **Critério de Decisão:** Rejeição prospectiva de $H_0$ ao nível $\alpha = 0{,}01$ se e somente se $E_t \ge 100$ em qualquer $t \ge 1$.

---

## 13. Limitações

- **Acesso ao Repositório:** Impossibilidade técnica de ler diretamente os arquivos `.md` do GitHub nesta sessão devido a bloqueio de rede (`PERMISSION_DENIED`).
- **Acesso a Bases Pagas:** Parte dos artigos clássicos teve apenas metadados, DOIs e resumos verificados, sem leitura integral do texto pago.
- **Poder Estatístico Prospectivo:** Efeitos reais muito pequenos exigem horizontes temporais de anos ou décadas para detecção via *e-processes*.

---

## 14. Conclusões

O **Mega-Sena Analytics** possui base computacional sólida e resultados preliminares honestos e coerentes com a teoria estatística. Ao incorporar a **Distribuição Bernoulli Condicional regularizada**, testes corrigidos para **dependência negativa** e validação prospectiva via **e-processes**, o projeto estará pronto para operar como um laboratório aberto de rigor acadêmico para auditoria de aleatoriedade e inferência sequencial.

---

## 15. Referências Bibliográficas

Todas as referências citadas neste documento estão verificadas e formatadas em `REFERENCIAS.bib` e `REFERENCIAS_PRIORITARIAS.md`.