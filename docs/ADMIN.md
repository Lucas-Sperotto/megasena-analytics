# Manual do administrador — v1.0.0rc1

## Pré-requisitos e isolamento
Linux, Python 3.10+, módulo venv, Git e espaço local. GCC/G++/make para CPU, MPI e CUDA opcionais. Não instalar pacotes de sistema automaticamente. Use conta sem root, sem alterar Stargate Control, Cloudflare, SSH, firewall ou Docker. Escolha diretório próprio, por exemplo /srv/projects/megasena-analytics, com permissão de escrita. Para testar a candidata sem alterar instalação em uso, clone em outro diretório.

    git clone --branch main https://github.com/Lucas-Sperotto/megasena-analytics.git megasena-analytics-rc
    cd megasena-analytics-rc
    git log -1 --oneline
    bash scripts/install.sh core

Para reproduzir uma revisão histórica, confira o SHA registrado no manifesto e use `git switch --detach SHA` em checkout separado. Em CPU antiga (Stargate master), use `MEGASENA_VENV=data/venv-core bash scripts/install.sh core` e o Python desse ambiente; não reutilize ambiente científico que falhou com SIGILL. No hardware moderno, instale science/full em ambiente independente.

core instala apenas venv, science instala dependências de XLSX/MILP/ML clássico, full acrescenta XGBoost, Parquet e PyTorch CPU. Os perfis opcionais precisam de rede e podem usar espaço substancial. A instalação não baixa sorteios nem ativa serviços. O script executa testes e grava evidências; examine os skips. Se venv estiver ausente, solicite ao administrador o pacote apropriado ao SO. Não use pip como root.

## Dados e validação
    .venv/bin/python -m megasena.ops preflight
    .venv/bin/python -m megasena bulk
    .venv/bin/python -m megasena sync
    .venv/bin/python -m megasena audit-db
    PYTHON=.venv/bin/python bash scripts/acceptance.sh

Se bulk falhar, use arquivo oficial local ou sync. Compare amostra de concursos com a fonte oficial. Execute testes nativos em nó alocado:
    PYTHON=.venv/bin/python NATIVE=1 EXACT=1 bash scripts/acceptance.sh

MPI e CUDA requerem validação adicional conforme docs/HPC.md. Use G01–G10 de docs/AUDIT.md. Ausência de GitHub Actions não é sucesso de CI.

## Backup e restauração
    .venv/bin/python -m megasena.ops backup backups/baseline-01
    .venv/bin/python -m megasena.ops verify-backup backups/baseline-01
    .venv/bin/python -m megasena.ops restore backups/baseline-01 data/restored.sqlite
    .venv/bin/python -m megasena --db data/restored.sqlite audit-db

O backup usa SQLite backup API e inclui a base com revisões, não relatórios, configs, fontes XLSX nem outros dados do cluster. O manifesto identifica hash, versão e auditoria. Faça cópias adicionais protegidas de data/sources, data/experiments, config e reports de acordo com a política local. Retenção e cópia externa são responsabilidade do administrador. Backup parcial sem manifesto válido não pode ser restaurado. O comando restore cria arquivo novo e recusa sobrescrita, inclusive se existem sidecars WAL/SHM/journal. Para trocar a base ativa, primeiro pare coletores, pipeline e dashboard, faça backup atual, confirme ausência de processos usando SQLite, preserve a base anterior e seus sidecars, e só então configure o novo arquivo ou faça substituição manual controlada. Não faça troca com escritores ativos. Teste recuperação antes de ativar rotina diária.

## Dashboard e saúde
    .venv/bin/python -m megasena serve --port 8766
Em outro terminal:
    .venv/bin/python -m megasena.ops health --port 8766

O health verifica integridade local e resposta do endpoint /healthz; não autentica o servidor remoto nem mede recursos do cluster. Exit 1 se degradado. O painel é privado, sem autenticação própria, ligado exclusivamente a loopback. Use:
    ssh -N -L 8766:127.0.0.1:8766 USER@STARGATE_HOST

Substitua pelo endpoint SSH autorizado. Não publique diretamente. Não há suporte a múltiplos usuários ou administração remota pelo painel.

## Serviços opcionais
Depois de validar manualmente e confirmar G01–G10, gere unidades para o caminho real:
    .venv/bin/python -m megasena.ops prepare-services var/units
    cat var/units/megasena-dashboard.service
    cat var/units/megasena-daily.service

As unidades geradas usam a base padrão no diretório do repositório e porta selecionada; não ativam nada. Revise arquivos existentes com o mesmo nome e não os sobrescreva inadvertidamente. Instale como usuário somente quando autorizado:
    mkdir -p ~/.config/systemd/user
    cp -n var/units/*.service var/units/*.timer ~/.config/systemd/user/
    systemctl --user daemon-reload
    systemctl --user enable --now megasena-dashboard.service
    systemctl --user enable --now megasena-daily.timer
    systemctl --user list-timers

Use apenas depois do aceite. Se já existem unidades, inspecione e atualize deliberadamente. O timer usa 04h do host, com atraso até 15 min. Limites dependem de cgroups; sem linger, serviços de usuário podem parar após logout e timers não disparar; só o administrador pode autorizar loginctl enable-linger para a conta apropriada. Não habilite automaticamente. Para parar:
    systemctl --user disable --now megasena-daily.timer megasena-dashboard.service
    systemctl --user stop megasena-daily.service

Logs: journalctl --user -u megasena-daily.service. Experimentos pesados ficam em nós alocados via Slurm, não na rotina diária do master. Não ativar rotina até que a base esteja completa e o consumo medido.
