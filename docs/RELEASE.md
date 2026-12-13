# v1.1.0 — lançamento de engenharia de pesquisa

Data da revisão: 13/12/2026. Escopo: marco versionado do laboratório local; não é autorização para produção, serviço externo ou uso preditivo. O aceite físico e de custódia refere-se às revisões explicitamente registradas, não a um novo benchmark. A revisão de lançamento altera metadados e documentação, não algoritmos. Tag e publicação somente depois de PR aprovada e integrada sob o Ruleset; não atribuir tag a commit não integrado.

## Evidências e gates

- [x] Core: 77/86 testes físicos no Stargate; 9 skips opcionais, nenhuma falha.
- [x] MyHoneyBee: 85/86 testes no ambiente CUDA original, MPI skip; recuperação física do backup no Stargate.
- [x] Locks físicos Science 80/86, Full CPU 83/86, CUDA 85/86, zero falhas; testes repetidos, não testes distintos. CI reinstala Science com hashes.
- [x] 44 arquivos públicos verificados nas duas máquinas, no commit f9a74a5518a01302e39244ffd1b32878d3823c8c.
- [x] Custódia privada dos sete originais e 80 entradas de wheels em dois hosts, conferência dos arquivos de transferência.
- [x] Ruleset ativo na main, PR, nove checks estritos, sem bypass, sem force push/exclusão.
- [ ] CI da revisão de lançamento, merge e tag v1.1.0 no commit integrado.
- [ ] Publicação da release de pesquisa (não implantação).

O aceite da engenharia não encerra G01–G10 para produção. G03/G07: MPI local em CI não substitui MPI físico multinó; G04: base internamente íntegra não prova origem oficial, inclusive concursos 308/309; G06: recuperação validada, mas quotas/scheduler/serviços não homologados; G08: achados científicos e segurança externa pendentes; G10: não há autorização de implantação. G01/G02: evidências nos perfis e revisões documentados; G05: dashboard local/túnel, sem exposição externa; G09: merge protegido necessário para o lançamento. Não habilitar serviços ou expor dashboard. Sem demonstração de vantagem preditiva prospectiva.

Referências: [aceite de engenharia](audits/2026-12-12/review/ACEITE-V1.1.md), [custódia](audits/2026-12-12/review/ARQUIVO-PRIVADO-V1.1.md), [locks](../locks/README.md).

---

# Histórico: release candidate 1.0.0rc1 — 2026-12-07

Status: candidate prepared, not approved for production. Versions 0.6–0.9 were stacked on main v0.5 because CI was unavailable or startup_failure. The cumulative v1.0 PR targets main and retains all prior commits. Do not merge without evidence; when validated, use a regular merge preserving ancestry, then reconcile the superseded PRs. Do not squash a stacked chain without a deliberate migration plan. No stable 1.0.0 tag until operational acceptance.

## Deliverables
Installer profiles core/science/full, operational preflight, health check, SQLite backup/verification/restore into a new file, generated user units, user/admin guides, all prior science modules and acceptance runner.

## Checklist
- [ ] Candidate commit and environment captured; all mandatory core tests pass.
- [ ] Optional dependency tests pass or explicitly scoped out.
- [ ] Native CPU and MPI tests, full exact histogram; CUDA if hardware supports it.
- [ ] Official API/XLSX and real data verified; database audit.
- [ ] Backup and restoration drill with matching dataset hash.
- [ ] Full pipeline completed, resume verified, reports accessible.
- [ ] Browser and SSH tunnel tested, no public bind.
- [ ] Slurm quotas, storage and service templates verified on actual infrastructure.
- [ ] Independent scientific/security review and G01–G10 evidence approved.
- [ ] Cumulative PR merged, release tag created on exact accepted commit.
- [ ] Explicit deployment authorization and rollback procedure.

No production go-ahead implied by a prepared installer. No external server access from this change. No model performance, predictive advantage or hardware benchmark claim. Installation does not activate services. Core dependencies are stdlib, optional dependency ranges are not a lockfile; record pip freeze. Backup scope is SQLite only. Report storage is trusted local storage. No authentication in the dashboard. See AUDIT.md.
