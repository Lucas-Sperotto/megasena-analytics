# Conferência integral MyHoneyBee — 13/12/2026

Pacote recebido: aceite-v11-myhoneybee.tar.gz, 6964 bytes, SHA-256 3ce40317c7e2b02599e47d325175b832ce8c5f931b0a4de751dd8537f3064046 (coincide com terminal do autor). Leitura direta sem extrair caminhos do TAR. Onze arquivos regulares. Código executado e6bbfb7857a0f5eafaf87554dbafbaabcf4b2ac5, source SHA-256 7ab29097e0ec296246c8abcf457bca3d2954079947d68773c2ede34fe5246fd3. O código validado não foi alterado por esta documentação.

## HPC

| Modo | C compute (s) | C++ compute (s) | OpenMP 1 worker (s) | OpenMP 2 workers (s) | Speedup paralelo | Eficiência |
|---|---:|---:|---:|---:|---:|---:|
| Simulação 100000 (mediana 3 repetições) | 0.001681520 | 0.001641692 | 0.001575490 | 0.000962389 | 1.637061520861107 | 81.8531% |
| Enumeração 50063860 (1 repetição) | 5.214052611 | 5.408076217 | 3.429480857 | 2.006703505 | 1.7090122424438583 | 85.4506% |

Tempos totais C/C++/OpenMP 2: 0.0022589410 / 0.0021498310 / 0.0015571240 s (simulação) e 5.2148488790 / 5.4092489860 / 2.0080765090 s (enumeração). Recalculei medianas, speedup contra o mesmo binário e todos os histogramas das repetições. Simulação [51401,38094,9495,972,36,2,0], igual ao Stargate (mesma semente e protocolo). Enumeração [25827165,18975060,4743765,496080,21465,324,1], coincide com C(6,k)C(54,6-k). No PC a enumeração OpenMP 2 levou 2.0067 s versus 7.9092 s no Stargate (~3.94x compute, observação entre máquinas, não escalabilidade). Os binários CPU foram reutilizados; uma repetição da enumeração não mede variabilidade. CUDA passou no teste físico, mas estes JSONs de benchmark não medem GPU. Não inferir independência RNG dos histogramas.

## Ambiente

CPython 3.12.3, Linux WSL2 x86_64, glibc 2.39. Inventário de 41 distribuições (incluindo pip, setuptools, wheel e bibliotecas CUDA). pip check: No broken requirements found. O freeze original consta em [snapshot](../../../../locks/observed-cuda-py312-linux-x86_64.txt) (caminho a partir da raiz: locks/observed-cuda-py312-linux-x86_64.txt). Versões principais: NumPy 2.5.5, SciPy 1.18.1, scikit-learn 1.10.0, XGBoost 3.4.1, Torch 2.9.1+cu130, PyArrow 23.0.1, openpyxl 3.1.5. Não são hashes dos wheels originais. Suíte: 85/86 aprovados, MPI skip; nativos 6/7, MPI skip. Avisos de fork e convergência MLP registrados. O pacote integral foi conferido, mas não publicado; preserva logs locais e características de máquina.

## Hashes

- benchmark.json: 15d2a74af5f3ef5d523f11f7f5e819a1e7d1d1613f8466fe9a165364c34cd293
- enumeration.json: f006287efd59545ec06d625682ddceedf0f022bd00aeed08cbf9673802778faf
- pip-freeze.txt: 041b4daac692ba315d25fd6ed696a5f020d935507c3cb97f9354906e73874306
- environment.json: 69aa8f41e38dce17037517cec5c5681b41e731396697e9962033bb8e272a59cd
- tests.log: 1f9848ace407b6045be3a2936cd4fb1ad9de67e476b11f97239851b28281c891
- native-tests.log: 18b74ec3a8ab3065f657450fd2f518598c4e9d312ed41d3acce8edff3864255f

## Próximo gate

Ferramenta de lock preparada em scripts/lock-profile.py. Ainda requer downloads reais e reinstalação isolada com hashes. O perfil CUDA reproduz exatamente as versões observadas; science e full-cpu são conjuntos candidatos separados, resolvidos com versões comuns fixadas e torch CPU explícito. Não declarar wheel de origem idêntico ao histórico, nem afirmar aceite dos novos ambientes sem os logs. A main, proteção, arquivo privado e release continuam gates distintos.
