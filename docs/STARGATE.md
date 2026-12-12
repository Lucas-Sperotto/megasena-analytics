# Implantação isolada no Stargate

Não precisa de root, Docker, banco externo ou GPU. Não altera serviços do Stargate Control nem Cloudflare. Use uma conta não privilegiada, diretório próprio e Python 3.10+.

    cd /srv/projects
    git clone https://github.com/Lucas-Sperotto/megasena-analytics.git
    cd megasena-analytics
    python3 -m unittest discover -s tests -v
    python3 -m megasena sync --limit 10
    python3 -m megasena sync
    python3 -m megasena report > /tmp/megasena-report.json
    python3 -m megasena serve

Se /srv/projects não for gravável, clone em ~/projects. Para análises prolongadas, use nohup e scripts/run-report.sh (ver ADMIN.md); não é necessário tmux. A primeira coleta é retomável; não remova o banco para tentar novamente. Verifique se a saída remaining é 0. Use a API apenas com cadência moderada; não contorne bloqueios.

No cliente, abrir túnel SSH autorizado:
    ssh -N -L 8766:127.0.0.1:8766 usuario@host

Abrir http://127.0.0.1:8766. Não publicar porta ou encaminhar via Cloudflare sem revisão.

## Atualização diária opcional
Após a coleta completa, configure manualmente em crontab -e (adapte caminho, python e horário):
    30 3 * * * cd /srv/projects/megasena-analytics && data/venv-core/bin/python -m megasena sync >> data/sync.log 2>&1

Não agende simultaneamente com coleta manual. Backup consistente com a API SQLite backup, não copie apenas o .sqlite em atividade. Para rollback de código, pare o painel e volte ao commit validado. Dados locais ficam fora do Git.

## HPC
Teste pequeno no master:
    python3 -m megasena simulate --trials 100000 --workers 2

Para experimentos maiores use nó de computação; se Slurm estiver operacional, a partir da raiz:
    sbatch hpc/simulate.slurm

A simulação não requer internet. Não utilize todos os núcleos do master. Ajuste recursos e tempo conforme as políticas do cluster. MPI e CUDA estão disponíveis desde a v0.5, condicionados às ferramentas e ao hardware.

## Atualização v0.2
Pare painel e coleta antes da atualização; preserve o banco usando sqlite3 backup.
    git pull --ff-only
    python3 -m unittest discover -s tests -v
    python3 -m venv .venv
    .venv/bin/python -m pip install -r requirements-bulk.txt
    .venv/bin/python -m megasena bulk
    python3 -m megasena sync
    mkdir -p reports
    python3 -m megasena infer --reps 999 --seed 42 > reports/inference.json
    python3 -m megasena export reports/draws.csv

Se o download consolidado falhar, use arquivo oficial local (bulk --file) ou a coleta incremental v0.1. O banco existente é preservado. Parquet é opcional e pode exigir mais memória; prefira CSV no master. Não execute coletores concorrentes.

## Atualização v0.3
Interrompa processos anteriores, git pull --ff-only e execute testes. Sem migração adicional do banco. START=101 END=200 sbatch hpc/evaluate.slurm (ajuste intervalo). Resultados em reports/. Consulte docs/EVALUATION.md para dados financeiros opcionais. Sem alterações de rede ou serviços.

## Atualização v0.4
Após git pull --ff-only, rode testes. Otimização não usa banco. Exemplo no master: python3 -m megasena optimize --games 5 --candidates 60 --iterations 10 --method compare. Instale SciPy somente em venv para MILP; reserve nós de computação para instâncias maiores. Execute sbatch hpc/optimize.slurm se Slurm operacional. Não há alteração de rede ou serviços.

## Atualização v0.5
Após git pull --ff-only, make -C hpc cpu e testes. Execute benchmarks curtos no master com no máximo dois workers inicialmente. MPI e GPU são opcionais; confirme software, arquitetura e alocação. Consulte docs/HPC.md e scripts hpc/*.slurm. Nenhum serviço existente será alterado.

## Atualização v0.6
Após git pull --ff-only e testes, modelos uniforme e Bayes não exigem dependências. Para modelos clássicos, instale requirements-ml.txt em venv. XGBoost e PyTorch CPU são opcionais; prefira nó computacional. Consulte docs/ML.md. START=101 END=150 sbatch hpc/ml.slurm após configurar venv. Não há alterações em serviços.

## Atualização v0.7

Após integrar a versão, execute git pull --ff-only, testes e python3 -m megasena serve --port 8766 --reports reports. Use túnel SSH autorizado e confirme a porta disponível. O servidor permanece em 127.0.0.1, não altera Cloudflare, firewall, Docker ou outros serviços. Não publique este servidor diretamente. Consulte docs/DASHBOARD.md.

## Atualização v0.8
Execute testes antes de usar o pipeline. A coleta diária é opcional, não habilitada automaticamente. Use scripts/daily.sh com flock, após confirmar histórico completo e configuração. Para automação, prefira uma conta sem privilégios e um nó de computação para experimentos pesados. Consulte docs/AUTOMATION.md; nenhum serviço existente é modificado.

## v0.9 — aceite antes de implantação
Execute bash scripts/acceptance.sh e python3 -m megasena audit-db. Confira docs/AUDIT.md e registre os resultados de dependências opcionais, API real, MPI multinó, CUDA (se disponível), Slurm e systemd. Não habilite serviços até concluir testes pertinentes e backup. Confira a versão e o commit validados antes da implantação.

## v1.0.0rc1

Use a separate checkout or stop existing Mega-Sena processes before updating. Follow docs/ADMIN.md: preflight, local installation/test evidence, official source ingestion, read-only audit, backup and recovery drill, pipeline and private dashboard. Prepare user units only after manual smoke tests. No changes to the existing Stargate Control stack.

## Compatibilidade de CPU e execução prolongada

No Xeon 5160, o ambiente científico apresentou SIGILL durante import de NumPy. A ausência de SSE4.1/SSE4.2/AVX é compatível com um requisito de instruções de wheels modernos, mas a instrução exata não foi isolada. Preserve data/venv-core, sem instalar NumPy nesse ambiente; use MyHoneyBee para as dependências científicas. O CLI serializa sync e bulk por caminho canônico da base (sidecar .collect.lock); não remova o lock enquanto houver coletores. A rotina daily mantém também seu lock de agenda. Não misture versões antigas do coletor com as novas. Não altere pacotes de sistema ou reinicie o master para executar testes.
