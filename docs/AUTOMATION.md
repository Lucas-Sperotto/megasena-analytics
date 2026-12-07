# Automation v0.8

The CLI pipeline executes fixed allowlisted stages sequentially against a consistent SQLite backup. It freezes the draw history, config, code hash, Git commit, Python/platform and relevant library versions. Each stage runs as a child process without shell, with bounded runtime, output-size checks, thread hints and a separate log. The original database is never used by stage subprocesses. Outputs are atomically written to the experiment directory and copied into the flat dashboard report directory. Resource limits in config are validation bounds, not hard OS quotas; use Slurm or systemd cgroups for memory/CPU. No betting or public access.

## Commands
    python3 -m megasena pipeline --id baseline-01 --config config/pipeline.json
    python3 -m megasena pipeline --id baseline-01 --resume
    python3 -m megasena compare-runs baseline-01 baseline-02

Requires complete history from contest 1; default evaluation/ML require at least 42 contests. Uses a trailing test window of at most 50 contests; exploratory rolling evaluation, not a preregistered prospective protocol. For scientific confirmation use independently fixed windows from earlier CLI commands. By default only uniform/Bayes ML is enabled and one worker; heavy models are opt-in in config. The pipeline does not automate all optional modules (finance, native HPC, anomaly, MILP), which retain their own CLI and Slurm commands.

Data layout: data/experiments/RUN_ID/{manifest.json,snapshot.sqlite,STAGE.json,STAGE.log}. Completed outputs are reused only if their SHA-256 matches. Failed or running stages restart from the beginning; this is stage-level recovery, not in-stage checkpoints. Resume requires identical code and environment metadata and unchanged snapshot. A new experiment directory with no manifest (e.g. interrupted during snapshot) must be inspected manually and a new ID used. Comparison reports metadata and output hash equality; no automatic statistical ranking. Disk usage grows with runs, so monitor storage and archive deliberately.

## Optional daily task
Run manually first:
    bash scripts/daily.sh
It updates the API incrementally then runs the pipeline. It does not retry indefinitely or hide a collection failure. Do not run manual collectors concurrently. Use only after initial successful historical import. The daily lock covers other invocations of the same script, while pipeline lock covers pipeline runs using the same root. Local filesystem required for locks; validate distributed filesystem semantics before multi-node use.

## Slurm
    sbatch hpc/pipeline.slurm
Requires shared project/storage, configured scheduler and matching Python. Default config uses one CPU and requests 2 GiB; adjust both resource allocation and config deliberately. No automatic Slurm installation, submission or daemon configuration.

## Optional persistent services
Templates under deploy/systemd are disabled by default. Adapt WorkingDirectory and ExecStart to the actual absolute installation path (e.g. /srv/projects/megasena-analytics), Python executable and local resource policy. Review CPU/memory limits and ensure daily pipeline runs on an appropriate host. For user units, copy the edited templates to ~/.config/systemd/user/ and run systemctl --user daemon-reload. Manually enable only after verification:

    systemctl --user enable --now megasena-daily.timer
    systemctl --user enable --now megasena-dashboard.service
    systemctl --user list-timers
    journalctl --user -u megasena-daily.service

Timer uses host local time and random delay; persistent timers catch up missed runs. A user service may stop on logout unless the administrator explicitly enables lingering. CPU/memory cgroup support varies. Do not change system services or enable lingering automatically. Dashboard remains loopback only and requires authorized SSH for remote access.

Disable with systemctl --user disable --now megasena-daily.timer megasena-dashboard.service; if a daily job is running, stop megasena-daily.service explicitly. Keep snapshots and logs for audit.
