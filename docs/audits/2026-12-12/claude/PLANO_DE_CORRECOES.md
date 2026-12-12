# Plano de correções — Mega-Sena Analytics

Referência: `AUDITORIA_INTEGRAL_CLAUDE.md`, commit auditado `4e289da`. **Nenhuma correção foi aplicada pela auditoria.** Este plano é uma proposta para revisão do autor.

**Esforço estimado:** P (até meio dia), M (1 a 3 dias), G (mais de 3 dias). Cada item indica o critério de aceite verificável.

## Prioridade P1 — antes de qualquer release estável ou da fase prospectiva

| # | Achado | Ação | Arquivos | Critério de aceite | Esforço |
| --- | --- | --- | --- | --- | --- |
| 1 | AUD-04 | Trocar `git clone --branch feat/scientific-lab-v1.0` por `main`, num commit ou tag aceitos | docs/ADMIN.md:6 | Nenhum `.md` referencia branch de feature para instalação; o teste de documentação passa | P |
| 2 | AUD-01 | Fechar a PR #13 com comentário. Se quiser elevar o piso, usar `torch>=2.15,<3` | requirements-deep.txt | Job que valida todos os `requirements*.txt` com `packaging` | P |
| 3 | AUD-16 | Gerar lockfiles com hashes por perfil (core, science, full, cuda) com pip-tools ou uv; fixar ruff; job "locked" na CI | requirements-*.txt, ci.yml | `pip install --require-hashes -r lock-*.txt` verde; versões iguais às validadas fisicamente | M |
| 4 | AUD-22 | Revisar dados pessoais nos ZIPs; publicá-los (release, Zenodo com DOI ou LFS); assinar o manifesto (GPG ou Sigstore) | docs/experiments/2026-12-11-12/ | `verify-experiment-evidence.py` roda na CI sobre os ZIPs publicados; assinatura verificada | M |
| 5 | AUD-02 | Publicar análise de sensibilidade do teste de interseções (agrupado e 0–6), com a cronologia da mudança de protocolo | README da campanha, METHODOLOGY.md, inference.py | O relatório mostra as duas versões, com p e Holm, e a nota sobre os concursos 308/309 | P |
| 6 | AUD-30 | Refazer o desenho da fase prospectiva com análise de poder por simulação (curvas de rejeição por horizonte), futilidade e relatórios intermediários | docs/PREDICTABILITY.md | Documento com a tabela de poder versionada e o script de simulação | M |
| 7 | AUD-31 | Definir o carimbo temporal confiável (RFC 3161 ou OpenTimestamps) mais depósito externo para cada previsão | docs/PREDICTABILITY.md, novo script | Script `verify-commitment` valida o carimbo antes de avaliar cada concurso | M |

## Prioridade P2 — próxima versão (1.1)

| # | Achado | Ação | Critério de aceite | Esforço |
| --- | --- | --- | --- | --- |
| 8 | AUD-07 | Calibração por quantis, inclinação e intercepto de recalibração (C/A) e diagrama de confiabilidade com IC | Teste sintético recupera inclinação 0,5 ± 0,05 | M |
| 9 | AUD-09 | Métricas de ML por período e aquecimento pré-especificado | O relatório inclui ΔBrier por período | P |
| 10 | AUD-08 | Modelos profundos: viés da cabeça em logit(0,1), pesos da cabeça em zero, parada antecipada com validação temporal, decaimento de peso | Em dados uniformes sintéticos, a média das saídas brutas fica em 0,1 ± 0,005 | M |
| 11 | AUD-10, AUD-11 | Relatar P(≥4), P(≥5) e P(6) exatas junto da cobertura; comparar com empacotamento em U60; corrigir o texto do PORTFOLIO | Tabela de otimização com as colunas de probabilidade; teste do teorema de exclusividade | P |
| 12 | AUD-12, AUD-13 | Publicar apenas o speedup paralelo com o mesmo binário; incluir a base de 1 worker e o IC | A tabela permite rederivar o speedup; teste no CSV | P |
| 13 | AUD-03 | Análise temporal pré-especificada (varredura com permutação, janelas fixas) | Relatório com p de ponto de mudança e tamanho/poder simulados | M |
| 14 | AUD-32 | Testes de validade: tamanho sob H0 (p uniforme), valores de referência, correção 54/59, binomial contra SciPy | Novos testes na CI | M |
| 15 | AUD-23 | Conferir os concursos 308 e 309 no registro oficial | Nota documentada com a fonte | P |
| 16 | AUD-05, AUD-06 | Atualizar ML.md (GPU) e INTEGRATION-AUDIT (mesclabilidade); `@dependabot rebase` nas PRs #11 e #12 e integrar após CI verde | Documentos coerentes com o código; PRs resolvidas | P |
| 17 | AUD-42 | Verificar e registrar proteção de branch, checks obrigatórios, varredura de segredos e alertas do Dependabot | Registro em docs/AUDIT.md | P |

## Prioridade P3 — planejado

| # | Achado | Ação | Critério de aceite | Esforço |
| --- | --- | --- | --- | --- |
| 18 | AUD-14 | `ThreadingHTTPServer` com limite, `do_HEAD`, `server_version` neutro | Teste: requisição lenta não bloqueia outra por mais de 1 s | P |
| 19 | AUD-15 | Preparar Cloudflare Access: allowlist de Host configurável e validação de JWT (assinatura, `aud`, `exp`) | Testes de JWT válido, expirado, de `aud` errado e ausente | M |
| 20 | AUD-17, AUD-43 | Ampliar o lint (F, E, B, UP, SIM) e remover imports e variáveis mortos | `ruff check` verde com o conjunto ampliado | P |
| 21 | AUD-18 | A CLI captura só exceções de domínio; opção `--debug` | Teste de traceback com `--debug` | P |
| 22 | AUD-20 | Derivar as constantes do painel dos CSV | Teste de consistência entre painel e CSV | P |
| 23 | AUD-21 | Acrescentar BY às famílias de 60 e 1.770 | Teste unitário do BY | P |
| 24 | AUD-24 | Unificar o lock de coleta e a recomendação de execução prolongada | Documentação única; teste de lock | P |
| 25 | AUD-25 | Documentar NumPy x86-64-v2 e a alternativa para o Xeon 5160 | Nota em REPRODUCIBILITY.md e STARGATE.md | P |
| 26 | AUD-38, AUD-39 | Testes preditivos por martingal e modelo conjunto q(S) (ver proposta v2) | Implementação com testes de normalização | G |

## Prioridade P4 — oportunidade

| # | Achado | Ação | Esforço |
| --- | --- | --- | --- |
| 27 | AUD-19 | Remover o `except` sem efeito em `ops.backup` ou limpar o diretório parcial | P |
| 28 | AUD-26, AUD-27, AUD-29 | `CC = gcc`; `reduction(+:hist[:7])`; `schedule(dynamic)` para a enumeração | P |
| 29 | AUD-28 | CUDA: histogramas por thread e redução por bloco | M |
| 30 | AUD-33, AUD-34, AUD-35 | Remover o caminho pessoal; licença SPDX (PEP 639); completar o CITATION.cff na release | P |
| 31 | AUD-36 | Limite de descompressão com contagem real | P |
| 32 | AUD-37 | Relaxar y_s no MILP | P |
| 33 | AUD-40 | Incluir a variância teórica da soma (1.647,0) e o valor-p | P |
| 34 | AUD-41 | Após autorização, arquivar as branches integradas como tags e removê-las | P |

## Ordem sugerida de execução

1. Itens 1, 2 e 16 (documentação e PRs).
2. Itens 3 e 4 (reprodutibilidade).
3. Itens 5, 11 e 12 (comunicação científica).
4. Itens 8, 9, 13 e 14 (rigor estatístico, versão 1.1).
5. Itens 6 e 7 antes de qualquer previsão prospectiva.
