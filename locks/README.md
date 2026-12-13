# Reprodutibilidade de dependências

O núcleo core não possui dependências externas; requirements-core.txt documenta isso. O ambiente CPython 3.14 do Xeon continua isolado. Este procedimento destina-se exclusivamente ao Linux x86_64 CPython 3.12 moderno.

O arquivo observed-cuda-py312-linux-x86_64.txt preserva o pip-freeze --all de 13/12/2026; SHA-256 041b4daac692ba315d25fd6ed696a5f020d935507c3cb97f9354906e73874306. Não é lock de artefatos. O script usa as versões observadas como pins; o perfil science usa somente raízes científicas e ferramentas, full-cpu inclui xgboost-cpu 3.4.1, Parquet e Torch 2.9.1+cpu (candidato), CUDA exige as 41 versões exatas. O PyTorch é baixado explicitamente do índice correspondente, demais wheels do PyPI. Não há fallback de índices, compilação de fonte ou instalação no venv original. A disponibilidade futura dos wheels não está garantida; falhas de resolução devem ser registradas, não contornadas trocando versões silenciosamente.

## Gerar e verificar no MyHoneyBee

    cd ~/projects/megasena-analytics
    mkdir -p reports
    for profile in science full-cpu cuda; do
        .venv-cuda/bin/python scripts/lock-profile.py --profile "$profile" --out "reports/lock-v11-$profile-NEW" || break
    done

Troque NEW por ID único. O script recusa diretório existente. Planeje espaço para downloads e venvs descartáveis, especialmente CUDA. Cada execução gera requirements.lock com hashes reais de wheels, wheels.json (manifesto), recipe.json, installed.json, logs, status.txt. Instala em novo venv exclusivamente do wheelhouse com pip --no-index --require-hashes, compara todo inventário instalado, executa pip check, importações e suíte de testes; CUDA requer dispositivo e ativa testes CUDA. No caso de falha, preserve o diretório para diagnóstico. Não use o mesmo diretório para nova tentativa. A ferramenta é testada offline em CI, não baixa bibliotecas gigantes em CI.

## Aceite

Examinar status, lock, manifestos e logs de cada perfil. Confirmar que os testes pertinentes realmente executaram (skips não equivalem a aprovações). Não arquivar wheels gigantes ou venvs no Git: manter cópia privada dos wheels e manifestos, publicar apenas locks e resultados revisados. Para reinstalar posteriormente em plataforma compatível, verificar os hashes e executar pip install --no-index --find-links WHEELHOUSE --require-hashes -r requirements.lock em novo ambiente. Hash prova bytes do artefato baixado, não prova origem dos wheels usados no passado nem substitui auditoria de licenças/segurança. Não usar estes locks no Xeon ou em outra versão do Python. O gate AUD-16 só será aprovado após verificação física dos três perfis.

## Reaproveitar downloads e preparar testes nativos

Se uma tentativa falhar depois dos downloads, preserve o diretório anterior. Execute com um novo --out e --reuse-wheelhouse DIRETORIO_ANTERIOR/wheels. A ferramenta copia e confere hashes dos arquivos, valida metadados de distribuição no nível superior (ignorando metadados vendorizados aninhados) e verifica pins e dependências. A origem dos wheels locais não é autenticada por esse procedimento; o manifesto registra reutilização, não novo download. Não misture perfis. Antes da suíte, compile CPU e, no MyHoneyBee, CUDA no próprio worktree: make -C hpc cpu; make -C hpc cuda NVCC=/usr/local/cuda-13.0/bin/nvcc NVFLAGS="-O3 -std=c++17 -arch=sm_89". Não execute a validação CUDA sem binário e dispositivo. A tentativa anterior falhou no validador de METADATA do setuptools, antes de instalar qualquer novo venv; essa falha não demonstra incompatibilidade do pacote.

## Correção do perfil full-cpu (13/12/2026)

Na segunda tentativa física, science e cuda concluíram instalação com hashes, pip check e testes em ambientes novos, no commit a6e090c8aa9003233c16b05f0e03b50ebb2bf7e1. Full-cpu foi rejeitado antes da instalação por conter dependência CUDA. A hipótese é o wheel XGBoost convencional, que fornece suporte GPU; PyPI disponibiliza a distribuição oficial xgboost-cpu 3.4.1 (https://pypi.org/project/xgboost-cpu/3.4.1/), com o mesmo módulo Python xgboost. A lista de wheels da tentativa deve ser conferida. O perfil full-cpu agora exige essa distribuição, proíbe xgboost convencional e dependências NVIDIA/Triton, e verifica torch.version.cuda e USE_CUDA de xgboost.build_info(). CUDA conserva os 41 pins originais. Os resultados science/cuda não devem ser repetidos apenas por essa mudança de perfil. Não remover wheels dos diretórios históricos: criar novo wheelhouse candidato, copiar apenas wheels CPU e baixar xgboost-cpu==3.4.1; reinstalar offline com hashes e conferir o resolver e pip check. A origem exata dos wheels históricos não é comprovada pelo snapshot. AUD-16 segue pendente até receber os manifestos e logs dos três perfis.

## Locks aceitos em 13/12/2026

[Arquivos definitivos](v1.1/linux-x86_64-cp312/) com os bytes originais do MyHoneyBee. A partir da raiz: `sha256sum -c locks/v1.1/linux-x86_64-cp312/SHA256SUMS.txt`. Science 14 wheels, full-cpu 25, CUDA 41. Testes 80/86, 83/86 e 85/86, sem falhas; skips de funcionalidades não previstas por perfil e MPI. Consulte [aceite físico](../docs/audits/2026-12-12/review/ACEITE-LOCKFILES-20261213.md). Não atualizar automaticamente os locks históricos; criar novo conjunto versionado e repetir teste em venv isolado. CI confere hashes e instala science com hashes; não baixa CUDA. Use os wheelhouses privados para reprodução offline.
