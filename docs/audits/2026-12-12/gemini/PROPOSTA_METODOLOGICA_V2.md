# Proposta Metodológica e Arquitetura Científica v2 — Mega-Sena Analytics

Esta proposta define uma nova arquitetura matemática, estatística e computacional para o **Mega-Sena Analytics**, projetada para eliminar riscos de *data snooping*, modelar corretamente o espaço amostral $\Omega_{60,6}$ e fornecer validação prospectiva com garantias matemáticas exatas.

---

## 1. Arquitetura em Quatro Módulos Independentes

Para evitar qualquer confusão conceitual entre auditoria, previsão e otimização, a v2 separa o sistema em quatro camadas ortogonais:

1. **Módulo 1 — Auditoria Estatística Rigorosa (`audit_v2`):** Testes de uniformidade corrigidos para dependência negativa (Joe, 1993) + detecção de pontos de mudança (*change-point*) para diagnosticar a origem do $p_{\text{Holm}} \approx 0{,}01032$.
2. **Módulo 2 — Modelagem Probabilística Conjunta (`cb_model`):** Estimação da Distribuição Bernoulli Condicional (Chen, Dempster & Liu, 1994) com regularização $L_2$ (*shrinkage* em direção à uniforme) e cálculo exato em log-espaço.
3. **Módulo 3 — Motor Prospectivo Anytime-Valid (`eprocess_engine`):** Pré-registro criptográfico pré-sorteio e acompanhamento contínuo via *e-processes* e misturas convexas (Ramdas et al., 2023; Grünwald et al., 2024).
4. **Módulo 4 — Otimização Combinatória e HPC (`combinatorics_hpc`):** Cobertura combinatória via *covering/lottery designs* (Gordon et al., 1995; Li & van Rees, 2002) e simulações Monte Carlo em CPU/GPU usando *Philox4x32-10* (Salmon et al., 2011).

---

## 2. Formulação Matemática e Equações

### 2.1 Distribuição Bernoulli Condicional Regularizada
Para $\boldsymbol{\theta} \in \mathbb{R}^{60}$ com restrição de identificabilidade $\sum_{i=1}^{60} \theta_i = 0$ e pesos $w_i = e^{\theta_i}$:
$$q(S \mid \boldsymbol{\theta}) = \frac{\exp\left(\sum_{i \in S} \theta_i\right)}{e_6(e^{\boldsymbol{\theta}})}, \qquad \log e_k(\mathbf{w}) = \text{LogSumExp}_{|A|=k}\left(\sum_{i \in A} \theta_i\right)$$

A estimação MAP (*Maximum A Posteriori*) com priori gaussiana $\theta_i \sim \mathcal{N}(0, \lambda^{-1})$ maximiza a função estritamente côncava:
$$\mathcal{L}_\lambda(\boldsymbol{\theta}) = \sum_{i=1}^{60} N_i \theta_i - T \log e_6(e^{\boldsymbol{\theta}}) - \frac{\lambda}{2} \|\boldsymbol{\theta}\|_2^2$$
com gradiente exato:
$$\nabla_{\theta_i} \mathcal{L}_\lambda(\boldsymbol{\theta}) = N_i - T \pi_i(\boldsymbol{\theta}) - \lambda \theta_i, \qquad \pi_i(\boldsymbol{\theta}) = \exp\left(\theta_i + \log e_5(\mathbf{w}_{-i}) - \log e_6(\mathbf{w})\right)$$

### 2.2 Validação Prospectiva via E-Process
Para uma grade de hiperparâmetros de regularização $\lambda \in \Lambda = \{10^1, 10^2, 10^3, 10^4\}$ (cada um definindo um modelo $q_t^{(\lambda)}$ ajustado exclusivamente em $S_{1:t-1}$), definimos a mistura convexa uniforme:
$$E_t^{\text{mix}} = \frac{1}{|\Lambda|} \sum_{\lambda \in \Lambda} \prod_{i=1}^t \frac{q_i^{(\lambda)}(S_i)}{u(S_i)}$$
Sob $H_0$, $\mathbb{P}_{H_0}(\sup_{t \ge 1} E_t^{\text{mix}} \ge 1/\alpha) \le \alpha$.

---

## 3. Pseudocódigo dos Algoritmos Centrais

### 3.1 Cálculo Estável de $\log e_k(e^{\boldsymbol{\theta}})$ em $O(Mk)$
```text
ALGORITMO LogElemSymPoly(theta[1..M], k):
    dp[0..k] <- -inf
    dp[0] <- 0.0
    PARA m = 1 ATÉ M:
        PARA j = min(m, k) DESCENDO ATÉ 1:
            dp[j] <- logaddexp(dp[j], dp[j-1] + theta[m])
    RETORNAR dp[k]
```

### 3.2 Cálculo de todas as Marginais $\pi_i(\boldsymbol{\theta})$ em $O(Mk)$ (Prefix-Suffix DP)
Em vez de recalcular $e_5(\mathbf{w}_{-i})$ 60 vezes ($O(M^2 k)$), utiliza-se programação dinâmica de prefixos e sufixos:
```text
ALGORITMO MarginalInclusions(theta[1..M], k):
    // prefix[m][j] = log e_j(theta[1..m])
    // suffix[m][j] = log e_j(theta[m..M])
    log_Z <- prefix[M][k]
    PARA i = 1 ATÉ M:
        log_e_minus_i <- -inf
        PARA j = 0 ATÉ k - 1:
            termo <- prefix[i-1][j] + suffix[i+1][k - 1 - j]
            log_e_minus_i <- logaddexp(log_e_minus_i, termo)
        pi[i] <- exp(theta[i] + log_e_minus_i - log_Z)
    RETORNAR pi[1..M]
```

---

## 4. Complexidade Algorítmica e Requisitos Computacionais

| Operação | Complexidade | Tempo Estimado (CPU / RTX 4050) |
| :--- | :--- | :--- |
| Cálculo de $\log e_6$ + 60 marginais $\pi_i$ | $O(Mk) \approx 360$ ops | $< 5 \, \mu\text{s}$ em C++/CPU |
| Ajuste MAP (L-BFGS, ~20 iterações) | $O(I \cdot Mk)$ | $< 0{,}5 \, \text{ms}$ por concurso |
| *Walk-forward* completo ($T = 3.097$) | $O(T \cdot I \cdot Mk)$ | $< 2 \, \text{s}$ em CPU single-thread |
| Simulação nula ($10^9$ sorteios, Philox) | $O(N_{\text{sim}} \cdot k)$ | $\sim 1\text{–}3 \, \text{s}$ na RTX 4050 (CUDA) |

---

## 5. Critérios Objetivos de Sucesso e Planejamento

1. **Auditoria ($p_{\text{Holm}}$):** Reproduzir o teste com a correção de Joe (1993) e testar estacionariedade em 3 blocos temporais de ~1.032 concursos.
2. **Critério de Sucesso Prospectivo:** O modelo só é considerado superior à uniforme se $E_t^{\text{mix}} \ge 100$ ($\alpha = 0{,}01$) em concursos futuros pré-registrados. Caso $E_t^{\text{mix}}$ permaneça próximo ou abaixo de 1, o resultado nulo é cientificamente conclusivo e igualmente publicável.
3. **Roadmap de Implementação:**
   - **Fase 1 (Semanas 1–2):** Implementar `LogElemSymPoly`, `MarginalInclusions` e otimizador L-BFGS com testes unitários exatos contra enumeração bruta para $M=15, k=4$.
   - **Fase 2 (Semanas 3–4):** Integrar correção de Joe (1993), análise de *change-point* e validação *walk-forward* histórica.
   - **Fase 3 (Semanas 5–6):** Implantar pipeline de pré-registro criptográfico (`eprocess_engine`) e migrar PRNG de simulação CUDA/OpenMP para *Philox4x32-10* auditado via *TestU01*.