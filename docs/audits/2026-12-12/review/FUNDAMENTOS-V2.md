# Fundamentos científicos v2 — proposta inicial, 12/12/2026

Recebidos os seis PDFs prioritários. Esta síntese deriva das seções relevantes, não é revisão por pares nem leitura crítica integral. PDFs de editoras não são redistribuídos neste repositório. As referências completas e os identificadores estão em BIBLIOGRAFIA.md.

## Referências e requisitos
| Fonte | Seção consultada | Requisito verificável |
|---|---|---|
| Joe (1993), pp. 181–188 | §§1–3 | AUD-02/32: covariância correta da amostragem sem reposição, margens individuais e pares; calibrar testes por simulação. |
| Chen, Dempster, Liu (1994), pp. 457–469 | §§1–3 | AUD-39: lei de tamanho fixo, máxima entropia dada a inclusão marginal, identificabilidade até escala, amostragem. |
| Chen e Liu (1997), pp. 875–892 | §§1–2, 4 | AUD-39: recursão de normalização O(Nk), probabilidades de inclusão, amostragem condicional exata. |
| Gneiting e Raftery (2007), pp. 359–378 | §§1–3 | AUD-07/39: escores próprios marginais e conjuntos; não confundir os alvos. |
| Ramdas et al. (2023), arXiv:2210.01948v2 | §§1–2 | AUD-30/31: martingais de teste, desigualdade de Ville e monitoramento válido sob H0. |
| Grünwald et al., arXiv:1906.07801v5 (2023; versão publicada 2024) | §§1–2, 5 | AUD-30/31: e-variáveis, crescimento logarítmico, continuação opcional; hipóteses compostas exigem cuidado adicional. |

## H0 e inferência
Se S_t é um subconjunto de tamanho k=6 de N=60, H0 é uniformidade condicional a todo o passado, não apenas margens uniformes. Para indicadores X_i: E X_i=k/N, Var X_i=p(1-p), Cov(X_i,X_j)=-p(1-p)/(N-1), i != j. Em T concursos independentes, a estatística de Pearson marginal corrigida por (N-1)/(N-k) tem limite qui-quadrado com N-1 graus de liberdade. Verificar contra Monte Carlo de subconjuntos e não contra multinomial de 6T extrações independentes. Relatar também a estatística de pares de Joe e testes de interseção agrupados/não agrupados, família de multiplicidade predefinida, precisão de Monte Carlo e análise de sensibilidade. A discrepância histórica não demonstra fraude, estabilidade ou previsão.

## Lei conjunta
q_theta(S)=exp(sum(theta_i para i em S) - log Z), com Z=e_k(exp(theta)). Fixar sum(theta)=0 para identificação. DP: D[0]=1; D[j]=0 para j>0; para cada peso w_i, atualizar j em ordem decrescente: D[j]+=w_i D[j-1]. Usar logsumexp para estabilidade. Marginal pi_i=w_i e_(k-1)(w sem i)/Z; pares analogamente com e_(k-2). A lei não é amostragem sequencial proporcional a pesos (Plackett–Luce). Ajustar log-verossimilhança penalizada L2, selecionando hiperparâmetros exclusivamente por validação temporal interna. MAP não é distribuição preditiva posterior integrada. Validar invariância a deslocamento, normalização por enumeração pequena, gradientes por diferenças finitas, margens e amostrador, caso uniforme e recuperação sintética sob alternativas.

## Escores
Brier marginal e log-loss binário avaliam margens, não a distribuição conjunta. Log-loss conjunto -log q(S_t), menor é melhor; referência log C(60,6). Ganho em nats log(q/u). KL é divergência esperada sob distribuição verdadeira; ganho observado é estimativa, não KL conhecida. Comparar uniformidade, modelo regularizado e mistura com uniforme, com resultados por concurso, incerteza e correção de seleção. Não multiplicar margens para obter probabilidade de um conjunto.

## Experimento prospectivo sem apostas
Para q_t normalizada e mensurável no passado, E_0=1 e E_t=E_(t-1) q_t(S_t)/u(S_t) é martingal não negativo sob H0. Ville: P(sup E_t >= 1/alpha) <= alpha. Calcular em log-espaço; misturas convexas com pesos iniciais fixos permitem comparar modelos sem selecionar retrospectivamente o melhor e-process. Protocolo deve definir família, regra de faltas, carimbo externo anterior ao sorteio e arquivo imutável de previsões. Hash e data Git sozinhos não provam anterioridade. Simular tamanho e poder em cenários uniformes, vieses estáveis e mudanças de regime, com IC de Monte Carlo; 200 concursos não têm poder suficiente no cenário da auditoria. Não iniciar contagem confirmatória sem registro e fonte oficial verificada. Nenhuma aposta monetária é necessária.

## Ordem de implementação e gates
1. Engenharia: documentação, isolamento, evidências, dependências e CI.
2. Inferência especializada e análise temporal exploratória (AUD-02/03/21/23/32).
3. Modelo conjunto e simulador sintético (AUD-39), baseline exato, testes matemáticos.
4. Regularização, avaliação temporal aninhada e escores conjuntos (AUD-07/08/09).
5. Dimensionamento e pré-registro externo; e-processes (AUD-30/31).
6. Otimização e HPC com comparações válidas; MPI físico e dados oficiais; dashboard e aceite.

Não declarar achados resolvidos sem evidência. A campanha 11–12/12 permanece congelada. Não há vantagem preditiva comprovada.
