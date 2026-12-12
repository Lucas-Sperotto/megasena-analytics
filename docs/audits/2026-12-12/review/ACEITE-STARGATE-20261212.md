# Aceite físico parcial — Stargate, 12/12/2026

Fonte: registro de terminal enviado pelo autor, não execução remota pelo revisor. Horários UTC dos arquivos de evidência. Não inclui credenciais, IPs, login SSH ou log integral.

## Inferência pós-auditoria

Revisão executada: e6fcb76f8f5909320e039fe2c88f8d54582d27f4; source SHA-256 05f19b13fce9518624e6d34cc5ed02834ec1f700643a7e9da5db2fc4431bf391. Banco congelado da campanha rodada-completa-20261211T125746Z, 3097 concursos. Comando: python -m megasena --db backups/rodada-completa-20261211T125746Z/draws.sqlite infer --reps 49999 --seed 42. A saída JSON foi lida após término, sem erro. Arquivo local reports/inference-post-audit-49999.json; o registro de terminal mostra os campos abaixo, não o JSON completo.

| Teste | Estatística | p | Holm original | Holm expandido |
|---|---:|---:|---:|---:|
| Uniformidade | 84.9615757184372 | 0.00344 | 0.01032 | 0.01376 |
| Interseções agrupadas | 7.63873482988681 | 0.1035 | 0.11632 | 0.11632 |
| Máximo lag-1 | 20.96 | 0.05816 | 0.11632 | 0.11632 |
| Interseções não agrupadas | 55.332594593281264 | 0.0026 | — | 0.013 |
| Interseções >=5 (contagem) | 1 | 0.01989776923294773 | — | 0.05969330769884319 |

Joe: 92.82838828495916, 59 graus de liberdade, mesmo p Monte Carlo 0.00344. Contagens de interseção 0–6: [1609,1206,254,25,1,1,0]. Esperadas sob H0: [1597.17814087847,1173.4370014617332,293.3592503654333,30.67809154148322,1.327417422468024,0.020036489395743755,0.00006184101665353011]. Probabilidade nula por par de interseção >=5: 0.000006491708789534007.

Os testes legados coincidem com a rodada anterior. A análise não agrupada corrobora a sensibilidade identificada pelo Claude (p independente 0.002463), sem ser confirmação independente porque o histórico foi usado para selecionar a análise. O evento raro isolado não rejeita a 5% após ajuste da família expandida. Não concluir fraude, dependência previsível ou viés persistente. A etapa de tamanho/poder e a confirmação oficial dos concursos 308/309 permanecem abertas.

## Engenharia — revisão e6bbfb7857a0f5eafaf87554dbafbaabcf4b2ac5

Source SHA-256 7ab29097e0ec296246c8abcf457bca3d2954079947d68773c2ede34fe5246fd3. Python 3.14.4, Linux 7.0.0-44, venv core sem bibliotecas científicas opcionais. Evidências locais: reports/environment-core-20261212T234515Z e reports/acceptance-20261212T234518Z-1948842.

| Gate | Resultado observado |
|---|---|
| Integridade pública | 24 suplementos e 14 originais textuais OK |
| Captura ambiente | Comando concluído |
| Engenharia isolada | 3/3, 1.021 s |
| Suíte integral core | 86 executados, 77 aprovados, 9 skips, 0 falhas, 16.197 s |
| Repetição nativa | 7 executados, 5 aprovados, 2 skips, 0 falhas, 0.245 s |
| Benchmark CPU e enumeração | Script NATIVE=1 EXACT=1 terminou com sucesso; JSONs ainda não examinados nesta revisão |
| Health porta 8767 | healthy=true, banco e dashboard ok |
| Banco local | 3097 concursos, última data 2026-12-10, 3097 revisões, zero payloads atuais sem revisão |
| Dataset SHA-256 | d963a69dad2c264ba30625b3aa042bb5522d06dfe1e71b8ad3f55dc0a225163a |

Skips: Parquet, CUDA nativo, MPI, ML clássico, PyTorch, ML CUDA, XGBoost, MILP, XLSX. Não somar testes repetidos como testes únicos. Os ResourceWarning do teste de HTTPError não impediram aprovação, mas requerem fechamento explícito dos handles em manutenção futura.

## Pendências de encerramento

- Restauração física do backup para arquivo novo ainda não demonstrada neste registro.
- MyHoneyBee: os 24 hashes dos suplementos passaram em e6fcb76, mas o aceite da revisão e6bbfb7 em .venv-cuda não foi demonstrado. O bloco de comandos para o PC foi executado por engano no Stargate e parou no cd; isso não é falha de CUDA.
- Requerer relatórios benchmark.json e enumeration.json e o JSON integral de inferência para conferência e arquivo. Não publicar logs de ambiente sem revisão.
- Locks científicos com hashes, política de arquivos binários e configurações de governança ainda pendentes. Versão de software permanece 1.0.0rc1; nenhum release estável ou serviço novo autorizado.
