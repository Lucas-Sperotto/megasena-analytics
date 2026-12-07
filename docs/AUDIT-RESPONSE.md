# Resposta à auditoria independente — 07/12/2026

Base da auditoria recebida: main efd4b08, candidata de03487. O relatório do Claude registra 65 testes na candidata anterior (4 skips), além de testes nativos CPU e validação matemática; essas evidências não são resultados do novo commit. Esta resposta registra mudanças e critérios de verificação, não uma nova auditoria independente.

| Item do plano | Tratamento |
|---|---|
| 1 | Aliases de cabeçalhos XLSX, inclusive Data do Sorteio; fixture sintética com cabeçalho documentado, não arquivo oficial obtido ao vivo. |
| 2 | Workflow ativo; execução do candidato anterior confirmada; exigir CI verde do novo commit. Proteção administrativa precisa ser configurada pelo proprietário se indisponível ao conector. |
| 3 | Sementes SHA-256 separadas por domínio, seed e índice de bloco; não demonstra independência matemática completa. |
| 4 | Speedup paralelo e eficiência relativos ao mesmo executável com um worker; comparação entre backends mantida separadamente; aviso de afinidade e topologia. |
| 5 | Proveniência estável nos JSON da CLI Python e ops; versões de protocolo continuam separadas. Binários nativos executados diretamente não incluem todos os metadados Python. |
| 6 | Testes CLI, sync/fetch simulados, Parquet, download simulado, Host, sementes, speedup, agrupamento; audit exige p=0,05 no caso dirigido. |
| 7 | README por tarefa em português, CHANGELOG, correções de metodologia e Stargate. |
| 8 | Exemplo de otimização em universo de 12 dezenas, pesos nos níveis 2 e 3. |
| 9 | PR cumulativa #10; integrar preservando ancestralidade após CI. Aceite físico permanece separado. |
| 10 | Erros previstos sem traceback; comandos de leitura não criam banco. |
| 11 | Enumeração integral exclui Python do padrão; seleção explícita respeita seu limite. |
| 12 | defusedxml obrigatório para XLSX; limites SciPy/scikit-learn revistos para <2. Dependências opcionais não são lockfile. |
| 13 | pyproject, lint inicial de erros críticos, Python 3.13/3.14 em job core; CI 3.10/3.12 com dependências opcionais. |
| 14 | CITATION com autor e versão; tags antigas, DOI/ORCID e Zenodo não criados sem aceite/identificadores. |
| 15 | Interseções agrupadas em 4+ na amostra e no Monte Carlo; protocolo explicitado. |

Complementos: pin de Actions por SHA verificado, Dependabot, compilação nativa com -Werror, workflow CUDA manual (não valida hardware), SECURITY/CONTRIBUTING, Slurm salva relatório, Host aceita porta local diferente, manual de linger. Formatação integral, medição CUDA de contenção, cobertura atual e auditoria de dependências completa ficam para trabalho posterior. Não há teste com API/XLSX oficiais reais neste ambiente. G01–G10 de AUDIT.md continuam aplicáveis à operação. Não publique a versão estável nem ative serviços antes do aceite físico e revisão final.
