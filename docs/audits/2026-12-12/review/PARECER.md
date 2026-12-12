# Parecer consolidado de revisão — ChatGPT, 12/12/2026

## Escopo e decisão

Revisão dos entregáveis originais Claude/Gemini e dos ZIPs já recebidos da campanha. A auditoria Claude descreve 43 achados: 1 alto (AUD-02), 12 médios, 16 baixos, 14 informativos; nenhum crítico identificado no escopo que conseguiu executar. Seu inventário tem 113 linhas de arquivos; matriz de rastreabilidade 51 registros; riscos 21. Relata 79 testes, 7 skips, portanto 72 aprovados, e 5 testes nativos aprovados em rodada adicional (2 skips), sem GPU/MPI. Não tratar como 79 testes aprovados nem somar execuções repetidas como testes distintos.

**Parecer: GO para pesquisa exploratória isolada e correções; NO-GO para release estável, exposição pública ou alegação de capacidade preditiva.** Não confundir reprodução pelo Claude com validação independente de todos os componentes. Gemini não acessou diretamente o repositório; sua proposta deriva de informações da solicitação e da literatura. Os resultados históricos não devem ser sobrescritos.

## 1. Conferências efetivamente refeitas nesta revisão

- CRC dos três ZIPs da campanha e todos os 102 SHA-256 internos (48, 19, 35) coincidem; SHA-256 externos correspondem ao manifesto da campanha. CRC do ZIP do auditor: íntegro, 32 entradas, SHA no manifesto desta pasta. Inspeção estática dos programas: caminhos absolutos de sandbox, arquivos de saída, sondas HTTP de loopback; não os executei automaticamente. Varredura simples de padrões comuns de credenciais sem correspondências nos ZIPs inspecionados; não é uma certificação de ausência de dados privados.
- Li os dados congelados da rodada avançada, 3.097 concursos, digest d963a69dad2c264ba30625b3aa042bb5522d06dfe1e71b8ad3f55dc0a225163a. Frequências 10=365 e 26=250; Pearson 84,9615757184372; interseções consecutivas [1609,1206,254,25,1,1,0]. O único par com ≥5 é 308/309. Cruzei a coincidência com fontes públicas secundárias (ver §2); API direta CAIXA inacessível nesta revisão.
- Recalculei Brier e Log Loss marginais a partir das previsões individuais dos 10 modelos da rodada mista e 5 da rodada CPU (15 séries, 3.057 alvos por série, 60 marginais por alvo; 2.751.300 entradas ao todo). Diferença absoluta máxima 5,56e-17, abaixo de 1e-12. Isso cobre os escores dos 4 modelos não executados pelo Claude, mas **não** constitui reexecução de seu treinamento ou auditoria independente do CUDA. O script desta revisão usa somente stdlib, sem treinar, extrair ZIPs ou alterar banco.
- A estrutura da matriz bibliográfica original tem 21 linhas e 12 colunas; lista prioritária e BibTeX têm 21 entradas cada. O registro bruto contém 71 candidatos únicos. O Python do log foi interpretado apenas para contar literais da lista, não executado. Conferência amostral/dirigida dos metadados em fontes acadêmicas externas registrada separadamente.

## 2. Inferência: o principal achado científico (AUD-02, AUD-03, AUD-23)

Claude reproduziu o teste original com 49.999 réplicas, p=0,00344, Holm=0,01032. Seu Monte Carlo independente, 1 milhão de réplicas, apresenta (arquivo mc_global_1e6.txt do ZIP do auditor):

| Estatística | Observada | p MC |
|---|---:|---:|
| Uniformidade marginal | 84,961576 | 0,003321 |
| Interseções agrupadas 0–3, 4+ | 7,638735 | 0,103345 |
| Interseções 0–6, não agrupadas | 55,332595 | 0,002463 |
| Máximo lag-1 | 20,96 | 0,057127 |

Recalculei o Pearson não agrupado dos dados: 55,3325945932813. A correção assintótica da estatística marginal é multiplicar por 59/54, devido à dependência intraconcurso; a MC do projeto já simula seis números sem reposição, portanto não necessita nova correção sobre a estatística simulada. Não aplicar a correção duas vezes. Na família exploratória de três testes que usa interseções não agrupadas, o Holm do menor p é 0,007389. Na versão agrupada original a conclusão sobre interseções não muda. Reportar ambas como análise de sensibilidade; não escolher a que rejeita. A validade da calibração MC depende de simulação correta e regra de análise fixa; a decisão retrospectiva permanece exploratória.

Sob H0 uniforme i.i.d., P(interseção ≥5 em um par) = 325/50.063.860 e P(ao menos um evento em 3.096 pares consecutivos) = 1 − (1 − 325/50.063.860)^3096 = 0,0198977692. Os indicadores de interseção consecutiva são independentes sob esse H0 (a distribuição condicional dada a história até o primeiro sorteio do par é constante). Isso é raro, não impossível, e a escolha retrospectiva do evento exige cautela. A concordância das dezenas 308/309 foi localizada em https://minhaloto.com.br/resultados/megasena/2001 e https://www.megasena.com/resultados/ano-2001; tentativa de acesso aos endpoints oficiais CAIXA /308 e /309 não retornou dados aqui. A matéria https://www.nsctotal.com.br/loterias/maior-coincidencia-da-mega-sena-o-sorteio-que-burlou-a-matematica-e-repetiu-o-resultado-em-4-dias também relata a coincidência. Não adotar seu enquadramento sensacionalista. O gate de autenticação oficial continua aberto.

Claude relata p≈0,323 na primeira metade e 7,5e-5 na segunda, máximo de mudança no concurso 1751 com p≈0,0515 por permutação. A diferença de significância entre subperíodos não é, sozinha, teste de diferença; a varredura não rejeita a 5%. Há indícios exploratórios de heterogeneidade, não demonstração de regime/causa física. O RMS relativo de aproximadamente 4,08% é estimativa ajustada do ruído para um modelo de marginais estáveis, não garantia de viés futuro. Considerar BY (dependência arbitrária), Holm e simulações específicas; BH é exploratório na família dependente.

## 3. ML e interpretação quantitativa

O modelo uniforme tem Brier realizado exatamente 0,09 em cada concurso, pois seis de 60 indicadores valem um. Para cada previsão p e resultado y:

ΔBrier = média[(p−0,1)^2] − 2 média[(p−0,1)(y−0,1)] = A−2C.

Sob H0, E[C|passado]=0. Variar p em torno de 0,1 só aumenta o erro esperado; sob uma alternativa, o ganho depende de o sinal superar a variância de estimação. O termo A é magnitude quadrática de desvio, não necessariamente todo ruído. A estimativa do ganho de um oráculo estacionário (1,67e-5 em Brier absoluto, ~0,019% relativo) não é um limite universal contra alternativas temporais ou interações. Os modelos já testados não superaram uniforme. Aquecimento, regularização, calibração e subtreino das redes merecem experimentos controlados; a causa do desempenho dos modelos profundos não foi isolada.

| Modelo CUDA quando aplicável | Brier recalculado | C/A (exploratório) |
|---|---:|---:|
| Uniforme | 0,090000000000 | indefinido |
| Bayes | 0,090098974301 | 0,09649 |
| Logistic | 0,090025823314 | 0,03995 |
| Forest | 0,090090176274 | −0,01423 |
| MLP | 0,090178198073 | 0,06554 |
| XGBoost | 0,090124268411 | −0,00144 |
| LSTM | 0,090281465303 | 0,07413 |
| GRU | 0,090303393856 | 0,04439 |
| Transformer | 0,090296442817 | 0,06929 |
| Ensemble | 0,090028574077 | 0,10727 |

C/A escolhido após ver os alvos não é fator de recalibração prospectivamente validado. Relatar bins por quantis, intervalos por concurso, inclinação e intercepto; validação interna temporal e aquecimento fixados antes. Não reclassificar os mesmos 3.097 concursos como amostra confirmatória.

## 4. Modelo conjunto e validação futura

As duas IAs convergem no modelo de Bernoulli condicional, q_theta(S)=exp(sum_{i em S}theta_i)/e6(exp(theta)), com sum(theta)=0 para identificabilidade. A família captura marginais, não todas as interações. Implementar DP estável em log-espaço e marginais por prefixo/sufixo O(Nk); verificar normalização por enumeração reduzida, gradiente por diferenças finitas, marginais somando k, amostragem e invariância à escala. Shrinkage/priors e validação temporal aninhada; iniciar com CPU pela baixa dimensão. L-BFGS é candidato, tempos do Gemini são estimativas, não benchmarks.

Com q_t normalizada e mensurável antes do sorteio, E_t=prod(q_t(S_t)/u(S_t)) é martingal não negativo sob H0 e Ville garante controle de nível alpha para cruzar 1/alpha. Mistura convexa pré-fixada de processos válidos continua válida; escolha retrospectiva do melhor processo não. Previsões precisam de carimbo temporal externo verificável (RFC 3161 ou outro mecanismo com prova temporal independente), hash, versões, fonte, prazo anterior ao sorteio, regra para faltas e registro imutável. Data local de commit Git não comprova horário de pré-registro.

Resultado do Claude em cenários sintéticos de direção aleatória e passado/futuro gerados sob a mesma alternativa, 300 trajetórias H1 por cenário:

| Horizonte | Rejeição, efeito pontual | Efeito menor |
|---:|---:|---:|
| 200 | 0,67% (2/300) | 0% |
| 500 | 13% | 0,33% |
| 1000 | 44,33% | 4% |
| 2000 | 82% | 12,33% |
| 4000 | 97% | 19,67% |
| 6000 | 100% | 26,33% |

Mediana de cruzamento 1.135 no cenário pontual (cerca de 7,3 anos se houver 156 concursos/ano), censurada no efeito menor. Não é previsão de duração real; há incerteza Monte Carlo e sobre a alternativa. A aproximação log(1/alpha)/KL do Gemini é escala de deriva idealizada, **não** tamanho amostral com poder garantido. Exigir simulações com mais trajetórias, incerteza, alternativas instáveis/nulas, pré-especificação e futilidade. No JSON eprocess_honest.json há Infinity como sentinela de censura, inválido em JSON estrito; converter para null e indicador censurado somente em derivados. Não alterar o original.

## 5. Cobertura e HPC

A auditoria demonstra que para dois jogos com interseção ≤1, um sorteio de seis dezenas não pode acertar ≥4 em ambos (a união das dezenas acertadas teria pelo menos 7). Logo eventos favoráveis são disjuntos; para seis jogos com essa propriedade a união é 6×21.790=130.740 resultados com ≥4, 6×325=1.950 com ≥5 e seis senas. É uma propriedade matemática sob H0, não capacidade preditiva ou aumento de valor esperado com prêmios fixos. MILP com universo reduzido tem garantia condicionada; função ponderada de cobertura não é probabilidade direta. Preservar a carteira histórica; não gerar novas apostas nesta revisão.

HPC: o speedup entre C e OpenMP mistura compilação e paralelismo. A função hpc.py calcula corretamente a eficiência contra o mesmo binário de 1 worker, mas a tabela não explicita a baseline individual de cada ensaio. Publicar ambas as noções separadas e os tempos de referência. A concordância de histograma não prova independência dos RNGs. O C independente do Claude usa fluxo aleatório por thread e caminhos de arquivo fixos; registrar seed, threads, compilador e corrigir validação de argumentos/fopen antes de converter em ferramenta oficial. O aviso TSan é hipótese de falso positivo, não prova conclusiva de inexistência de corrida. CUDA/MPI e otimizações de atômicos/escalonamento exigem testes físicos.

## 6. Operação e governança

Consultei o remoto: main em 4e289da, PR17 merged; PR11,12,13 abertas. O conector ainda reporta mergeable=false com base antiga 7969db0 para as três; isso não prova conflito atual. O Claude obteve merge-tree limpo para 11/12. Solicitar rebase e nova CI em vez de interpretar o campo isolado. A PR13 contém requisito inválido com versão local +cpu em >=, deve permanecer bloqueada. Não elevar a versão validada de PyTorch automaticamente. ADMIN.md realmente aponta para branch obsoleta; ML.md realmente ainda descreve CPU-only; .gitignore não ignora .venv-cuda. São correções pequenas para PR subsequente. Não alterei branches ou serviços nesta etapa.

Gates antes de release: resolução dos achados prioritários, evidências brutas acessíveis, fonte oficial, lockfiles por plataforma/dispositivo, teste estatístico sintético, teste MPI distribuído, testes de segurança para acesso externo, dependências/CI e autorização de implantação. Configuração de proteção da main e alertas não inferidos da auditoria. Não aprovar conclusão de fraude ou promessa de acerto.

## 7. Plano de trabalho proposto

Ver [triagem completa](ENCAMINHAMENTO.csv). Primeira PR: correções de documentação, isolamento de ambientes, dependências e controles básicos. Segunda: errata formal das duas estatísticas de interseção e dados de referência, robustez e testes sob H0. Terceira: Bernoulli condicional regularizada e testes sintéticos. Quarta: análise temporal aninhada, diagnóstico ML/calibração. Quinta: dimensionamento e infraestrutura prospectiva com pré-registro externo. Depois otimização matemática, HPC/MPI e dashboard ampliado com gates. Separar arquivamento dos relatórios de implementação; manter novos resultados em campanhas versionadas.

O material original é preservado sem endossar todas as afirmações. Revisão bibliográfica dirigida em [BIBLIOGRAFIA.md]. Nenhuma nova capacidade preditiva foi demonstrada.
