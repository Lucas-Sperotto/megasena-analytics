# Release candidate 1.0.0rc1 — 2026-12-07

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
