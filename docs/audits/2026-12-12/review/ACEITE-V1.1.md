# Aceite de engenharia v1.1 — 13/12/2026

Escopo: engenharia/reprodutibilidade, conforme roadmap posterior à auditoria; os itens científicos do plano original de Claude permanecem rastreados nas v1.2–v1.8. Não equivale a encerrar todos os 43 achados ou homologar produção. A versão 1.1.0 identifica um marco de pesquisa; a tag exige CI final e merge. Base de implementação e6fcb76f8f5909320e039fe2c88f8d54582d27f4.

## Evidências anteriores
MyHoneyBee: 24/24 suplementos SHA-256 OK; Stargate: quatro testes de inferência passaram, health saudável, 3097 concursos e digest original. Inferência 49.999 réplicas concluída e aceite físico core aprovado em e6bbfb7, com 77 testes aprovados, nove skips, sem falhas. Veja [registro do Stargate](ACEITE-STARGATE-20261212.md). Recuperação física e aceite CUDA da mesma revisão aprovados em 13/12/2026. Veja [conferência complementar](ACEITE-FISICO-20261213.md).

## Engenharia e gates
| Achado | Implementação/decisão | Gate restante |
|---|---|---|
| AUD-01 | PR13 rejeitada; validador PEP 508 em CI | CI da PR22 aprovada |
| AUD-04/05/06 | PR19 corrige manuais e consolida PR11/12 | revisão documental |
| AUD-16 | ferramentas CI fixadas, captura ambiente, core sem dependências | aprovado no escopo físico CPython3.12 Linux x86_64; ver ACEITE-LOCKFILES-20261213.md |
| AUD-19 | manifesto removido em falha de backup; destino reservado, teste de falha | restore físico em destino novo aprovado; ver conferência complementar |
| AUD-22 | PR21 publica 24 arquivos e manifesto; CI verifica 24+14, atributos preservam bytes | quatro ZIPs locais, licença/privacidade/assinatura e depósito autorizado |
| AUD-24 | lock por base para coletores CLI, relatório publicado só após JSON válido | testes físicos core aprovados; não usar coletores antigos simultaneamente |
| AUD-25 | documentação de SIGILL e ambientes separados | causa exata não isolada; não exigir NumPy no Xeon |
| AUD-42 | Ruleset 29396832 ativo, main protegida, nove checks estritos e sem bypass | proteção verificada pela API; alertas e secret scanning ainda não verificados |
| AUD-14/15/17/18/20/33/34/35/36/43 | permanecem rastreados | não publicar dashboard nem afirmar hardening integral |

## Aceitação física
1. Após CI/merge, esperar inferência anterior finalizar ou usar checkout separado; não atualizar código em meio a experimento que registra proveniência.
2. Stargate: verificar suplementos, rodar NATIVE=1 EXACT=1 bash scripts/acceptance.sh com Python core; health nas portas em uso; verificar backup congelado e restaurar para destino novo, conferir digest. Registrar saída e skips.
3. MyHoneyBee: repetir aceitação no venv CUDA já existente, MEGASENA_TEST_CUDA=1; verificar originais e capturar ambiente. Não instalar ou atualizar dependências no ambiente validado.
4. Revisar e arquivar evidências; validar locks por perfil e governança. Classificar cada gate como aprovado, falhou ou bloqueado, com motivo. Sem liberação estável enquanto existirem pendências.

A coleta oficial, MPI físico, testes estatísticos de tamanho/poder, validação prospectiva e acesso externo pertencem a gates específicos, não são aprovados por esta PR.

## Atualização 13/12/2026

Aceite físico core e CUDA, recuperação do backup e conferência do JSON integral do Stargate aprovados na revisão e6bbfb7857a0f5eafaf87554dbafbaabcf4b2ac5 (inferência na revisão anterior e6fcb76). A suíte MyHoneyBee teve 85 aprovados, 1 skip MPI, 0 falhas; o pacote completo foi recebido e conferido em [ACEITE-MYHONEYBEE-20261213.md](ACEITE-MYHONEYBEE-20261213.md). A documentação da evidência não muda o código validado. A custódia e a governança foram posteriormente comprovadas, conforme atualização abaixo. A validação de MPI distribuído e testes estatísticos de tamanho/poder não são substituídos por este aceite. Não há vantagem preditiva demonstrada.

Inventário, downloads, reinstalações isoladas e [lockfiles definitivos](../../../../locks/v1.1/linux-x86_64-cp312/) conferidos. Veja [aceite dos lockfiles](ACEITE-LOCKFILES-20261213.md). Os hashes dos wheels constam nos manifests; os binários permanecem fora do Git. Não confundir snapshot com lock final.

## Custódia e governança

A [política de arquivo privado](ARQUIVO-PRIVADO-V1.1.md) foi executada: duas cópias do ZIP consolidado e do TAR dos wheels, hashes conferidos pelo proprietário; os 80 wheels foram verificados antes de arquivar. A API confirma main protegida pelo Ruleset 29396832. Ver [registro final](ENCERRAMENTO-V1.1-20261213.md). GO para encerramento do escopo de engenharia de pesquisa; NO-GO para implantação pública/produção. CI e merge da revisão de lançamento precedem a tag.
