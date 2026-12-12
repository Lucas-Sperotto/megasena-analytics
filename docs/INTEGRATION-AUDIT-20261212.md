# Auditoria de integração — 12/12/2026

Snapshot da main antes desta PR: e46adb81662b25de03c1e352841590161de02075. Consulta via API GitHub: 17 branches, 16 PRs, 3 PRs abertas. Cada uma das 16 branches não-main tinha PR correspondente. Nenhuma branch foi apagada.

| PR | Estado | Evidência |
|---|---|---|
| 1–5 | Mescladas por squash | Árvores dos heads exatamente iguais às árvores dos commits de merge bba0208, d0b6fcd, d7b6bcf, 0e35d8d, efd4b08; divergência de SHA não implica código perdido |
| 6 | Mesclada | Head ancestral da main, ahead=0 |
| 7–9 | Fechadas sem merge individual | Heads ancestrais da main (ahead=0), incorporadas pela PR cumulativa 10 |
| 10 | Mesclada | Head ancestral da main; candidata 1.0.0rc1 |
| 14–16 | Mescladas | Heads ancestrais da main; correções, CUDA, documentação |
| 11 | Aberta | setup-python 7.1.0; antiga CI verde, branch divergente e mergeable=false; rebase e nova CI necessários |
| 12 | Aberta | checkout 7.0.1; antiga CI verde, branch divergente e mergeable=false; rebase e nova CI necessários |
| 13 | Aberta | torch >=2.15.0+cpu,<3; CI ml-deep falhou: local version label can only be used with == or !=. Não integrar requisito inválido |

Conclusão: nenhum trabalho funcional histórico identificado como perdido; PRs 7–9 não devem ser reabertas/mescladas novamente. As PRs 11–13 são pendências de manutenção, não versões científicas esquecidas. Não forçar merges, nem atualizar PyTorch validado fisicamente sem ensaio isolado. Os ZIPs brutos e suplemento da campanha ainda dependem da importação documentada, não confundir PR16 com publicação integral dos arquivos. MPI físico, fonte oficial independente, finanças e implantação externa pendentes. Esta auditoria é temporal, não uma garantia de estado futuro.
