# Auditoria externa assistida por IA e revisão bibliográfica — 12/12/2026

**Projeto:** Mega-Sena Analytics, Lucas Kriesel Sperotto. **Revisão auditada pelo Claude:** 4e289da2eba1d89166ec8928865dbeffe18d8436. Os relatórios são produtos de agentes de IA em ambientes distintos, não revisão por pares, certificação de segurança ou prova de previsão.

## Arquivos originais

- [Auditoria integral Claude](claude/AUDITORIA_INTEGRAL_CLAUDE.md), [inventário](claude/INVENTARIO_REPOSITORIO.csv), [riscos](claude/MATRIZ_DE_RISCOS.csv), [rastreabilidade](claude/MATRIZ_DE_RASTREABILIDADE.csv), [testes](claude/RESULTADOS_DOS_TESTES.md), [plano de correções](claude/PLANO_DE_CORRECOES.md), [proposta científica](claude/PROPOSTA_CIENTIFICA_V2.md).
- [Revisão Gemini](gemini/REVISAO_BIBLIOGRAFICA_GEMINI.md), [prioridades](gemini/REFERENCIAS_PRIORITARIAS.md), [BibTeX original](gemini/REFERENCIAS.bib), [matriz](gemini/MATRIZ_BIBLIOGRAFICA.csv), [proposta metodológica](gemini/PROPOSTA_METODOLOGICA_V2.md), [buscas](gemini/STRINGS_DE_BUSCA.md), [registro bruto](gemini/REGISTRO_ORIGINAL_DA_BUSCA.txt).
- scripts_auditoria.zip: recebido e inspecionado localmente, mas o binário original não foi transferido pelo mecanismo de leitura de texto. SHA-256 em [manifesto](SHA256SUMS.txt). O pacote contém 10 programas, LEIAME e 21 saídas/resultados (32 entradas ao todo). A execução depende de caminhos e bibliotecas do sandbox do auditor; não executar automaticamente.
- Os 14 arquivos textuais acima foram transferidos sem alteração de bytes, verificados pelo SHA do objeto Git calculado a partir de cada original; somente os nomes foram normalizados. O BibTeX e a matriz do Gemini chegaram com extensão .md, aqui identificados por seu formato real. Não foram corrigidos silenciosamente.

## Revisão e encaminhamento

- [Parecer técnico e científico consolidado](review/PARECER.md)
- [Conferência bibliográfica e fila de PDFs](review/BIBLIOGRAFIA.md)
- [Fundamentos e requisitos científicos v2](review/FUNDAMENTOS-V2.md)
- [Triagem dos 43 achados](review/ENCAMINHAMENTO.csv)
- [Manifesto de originais](SHA256SUMS.txt)
- [Reprodução da conferência de escores](review/recheck_campaign.py)

A auditoria foi arquivada sem alterar os algoritmos, a base histórica, as dependências, os serviços do Stargate ou o estado das PRs 11–13. O aceite está condicionado à resolução dos achados e à validação da fonte oficial. Nenhum achado é automaticamente encerrado pelo arquivamento.

## Importação dos binários

O autor possui os ZIPs originais e recebeu um pacote para importação local. Antes de publicar os arquivos, revisar informações de ambiente e a proveniência/licença de compilações de terceiros. O arquivo scripts_auditoria.zip deve ser copiado para claude/ sem descompactar ou modificar seu conteúdo. A campanha anterior possui manifesto separado. A verificação integral a seguir só passa quando o ZIP do auditor estiver presente:

```bash
(cd docs/audits/2026-12-12 && sha256sum -c SHA256SUMS.txt)
python3 scripts/verify-experiment-evidence.py docs/experiments/2026-12-11-12/evidence
python3 docs/audits/2026-12-12/review/recheck_campaign.py \
  docs/experiments/2026-12-11-12/evidence/rodada-avancada-20261212T123308Z.zip
```
