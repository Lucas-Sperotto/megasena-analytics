# Audit and release gates — v0.9

Status: development candidate; NOT approved for production. Review date 2026-12-07. Scope: the stacked v0.6–v0.9 branches and selected critical paths from v0.1–v0.5. This is a targeted static review, not a completed independent security audit. Previous CPU/MPI CI evidence belongs to v0.5, not this commit.

## Findings and corrections
| ID | Finding | Change | Verification required |
|---|---|---|---|
| A01 | API normalization could truncate floats and accept booleans | Strict integer parser; bounded contest IDs | regression test + real source |
| A02 | Historical conflict check preceded SQLite writer lock | BEGIN IMMEDIATE before read/write, including bulk transaction | regression and concurrent ingestion |
| A03 | API could return an older last contest or oversized response | reject stale latest and oversized JSON; validate payload | mocked and live tests |
| A04 | Report open had a symlink race | O_NOFOLLOW, regular-file check and bounded read | HTTP and filesystem tests |
| A05 | HTTP request parsing and slow socket exposure | catch malformed URL and socket timeout | HTTP tests |
| A06 | Pipeline trusted resumed config and stale success metadata | validate resumed config, invalidate old outputs/status on retry | pipeline tests |
| A07 | CI startup_failure with no jobs for v0.6/v0.7 | add manual trigger, concurrency and job time limits; retain existing jobs, add acceptance job | infrastructure must start jobs; root cause NOT verified |
| A08 | No integrated evidence runner | synthetic six-stage pipeline twice, exact math checks, DB audit, local evidence script | run on exact candidate commit |

## Mathematical checks
Independent combinatorial counts for k=0..6: 25827165, 18975060, 4743765, 496080, 21465, 324, 1. Sum 50063860; mean hits 0.6; at least 4 hits 21790. Model: uniform independent draws without replacement. Portfolio coverage is not equivalent to the probability of a specific combination. Marginal ML scores do not define a joint law. Block bootstrap is exploratory; rare unseen events and multiplicity are limitations. No predictive improvement or financial advantage established. Native GPU and multi-node work requires real hardware.

## Local validation

    bash scripts/acceptance.sh
    NATIVE=1 EXACT=1 bash scripts/acceptance.sh
    python3 -m megasena audit-db

Use the native command on an allocated compute node. The acceptance script writes environment, package versions, test logs and optional benchmark results to reports/acceptance-*/. Review skips explicitly; a green exit code does not mean optional libraries or hardware were tested. For full optional validation install the appropriate requirements in a venv and run with PYTHON=.venv/bin/python. Build MPI separately and rerun native tests; GPU testing requires MEGASENA_TEST_CUDA=1 and compatible hardware. For timing/memory measurement use /usr/bin/time -v where available, capture stderr separately and preserve the allocation metadata; no measured memory figures are asserted here.

## Release gates
| Gate | Requirement | Initial status |
|---|---|---|
| G01 | Full candidate tests, no unexpected skips | pending |
| G02 | Classical, XGBoost and deep model tests | pending |
| G03 | CPU/MPI agreement and full enumeration on candidate | pending; v0.5 evidence only |
| G04 | Official API/XLSX verification and actual DB integrity, cross-source sample | pending |
| G05 | Dashboard access, actual browser and SSH tunnel, no external bind | pending |
| G06 | Pipeline recovery, quotas, storage, scheduler and backup/restore on Stargate | pending |
| G07 | CUDA and multi-node MPI where supported; explicitly document unavailable hardware | pending |
| G08 | Independent statistical/security review and documented limitations | pending |
| G09 | Merge stacked branches after checks, identify exact commit | pending |
| G10 | User authorizes deployment after evidence review | pending |

Do not treat unavailable GitHub Actions as a passing test. If Actions remains unavailable, preserve logs from an exact Git checkout and review every required gate before merging. A manual workflow trigger and concurrency settings do not fix an account or runner startup restriction. Do not bypass branch protections.

## Operational constraints
Trusted local report and experiment directories; no multi-user production server or authentication; no public exposure; no automatic install of packages or enabling of systemd/Slurm. The daily job and pipeline have separate cooperative locks; manual writers must be coordinated. Stage timeout and output checks are not hard memory limits. Use OS/scheduler quotas. SHA-256 detects accidental divergence, not malicious replacement of both payload and hash. No immutable external evidence store. No full dependency pinning or independent supply-chain scan yet. No real history or Stargate benchmark was executed during this review.

## v1.0.0rc1 follow-up
Operational tooling and a consolidated PR are prepared. Gates remain pending until evidence for the actual candidate is available. See docs/RELEASE.md. No production authorization or completed independent audit implied.
