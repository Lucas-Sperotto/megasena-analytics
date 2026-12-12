"""Curated, versioned historical campaigns; no live computation or raw evidence exposure."""
import csv
import io
import json
import os
import stat
import math
from pathlib import Path
from . import dashboard as d

ROOT = Path(__file__).resolve().parent.parent / "docs" / "experiments"
CATALOG = {"2026-12-11-12": "11–12/12/2026 — Stargate e MyHoneyBee"}
SECTIONS = {
    "overview": "Visão da campanha", "statistics": "Estatística",
    "backtest": "Backtesting", "ml": "Modelos e calibração",
    "optimization": "Otimização", "hpc": "HPC e escalabilidade",
    "anomalies": "Anomalias", "portfolio": "Carteira histórica",
    "reproducibility": "Proveniência",
}
CSV_FILES = frozenset(("frequencies.csv", "ml.csv", "evaluation.csv",
    "inference.csv", "number_tests_top6.csv", "hpc.csv", "openmp.csv",
    "optimization.csv", "histograms.csv", "anomalies_top5.csv",
    "portfolio.csv", "milp_pool.csv", "temporal.csv", "patterns.csv",
    "cpu_gpu_ml.csv", "calibration.csv"))
FIGURES = frozenset(("frequencies.svg", "patterns.svg", "backtest.svg",
    "ml-brier.svg", "ml-logloss.svg", "anomaly.svg", "optimization-12.svg",
    "hpc-wall.svg", "openmp.svg"))
MAX_ASSET = 512 * 1024

def asset(campaign, kind, name):
    """Only curated version-controlled files, never user-supplied paths or ZIPs."""
    if campaign not in CATALOG:
        raise FileNotFoundError("Campanha inexistente")
    allowed = {"data": CSV_FILES, "figures": FIGURES,
               "": frozenset(("evidence-manifest.json",))}
    if kind not in allowed or name not in allowed[kind]:
        raise FileNotFoundError("Recurso inexistente")
    directory = ROOT / campaign / kind
    path = directory / name
    if directory.resolve() != directory or path.is_symlink():
        raise FileNotFoundError("Recurso inexistente")
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as f:
        if not stat.S_ISREG(os.fstat(f.fileno()).st_mode):
            raise FileNotFoundError("Recurso inexistente")
        raw = f.read(MAX_ASSET + 1)
    if len(raw) > MAX_ASSET:
        raise ValueError("Recurso excede limite")
    return raw

def read_csv(campaign, name):
    data = list(csv.DictReader(io.StringIO(asset(campaign, "data", name).decode("utf-8"))))
    if not data or len(data) > 5000 or any(None in r or None in r.values() for r in data):
        raise ValueError("Tabela incompatível")
    return data

def numeric(value):
    result = float(value)
    if not math.isfinite(result):
        raise ValueError("Número inválido")
    return result

def table_for(campaign, name, headers=None, sort=None):
    rows = read_csv(campaign, name)
    if sort is not None:
        rows.sort(key=lambda r: numeric(r[sort]))
    columns = list(rows[0])
    return d.table(headers or columns, ([r[k] for k in columns] for r in rows))

def csv_panel(campaign, name, title, theme, headers=None, sort=None):
    return d.panel(title, table_for(campaign, name, headers, sort)
        + d.link("/campaign/data", "Baixar CSV", theme, campaign=campaign, name=name))

def figure(campaign, name, theme, title):
    from urllib.parse import urlencode
    url = "/campaign/figure?" + urlencode({"campaign": campaign, "name": name})
    return d.panel(title, '<img loading="lazy" style="width:100%;height:auto;background:white" src="'
        + d.esc(url) + '" alt="' + d.esc(title) + '"><p>'
        + d.link("/campaign/figure", "Abrir SVG", theme, campaign=campaign, name=name) + "</p>")

def view(params, theme):
    campaign = params.get("campaign", "2026-12-11-12")
    section = params.get("section", "overview")
    if campaign not in CATALOG:
        raise FileNotFoundError("Campanha inexistente")
    if section not in SECTIONS:
        raise ValueError("Seção inválida")
    manifest = json.loads(asset(campaign, "", "evidence-manifest.json"))
    body = d.note("Campanha histórica congelada; não é uma previsão para o próximo sorteio.")
    body += '<form action="/campaigns"><label>Campanha <select name="campaign">'
    body += "".join('<option value="' + d.esc(k) + '"' + (" selected" if k == campaign else "")
                    + '>' + d.esc(v) + "</option>" for k, v in CATALOG.items())
    body += '</select></label><label>Seção <select name="section">'
    body += "".join('<option value="' + d.esc(k) + '"' + (" selected" if k == section else "")
                    + '>' + d.esc(v) + "</option>" for k, v in SECTIONS.items())
    body += '</select></label><input type="hidden" name="theme" value="' + d.esc(theme) + '"><button>Visualizar</button></form>'
    body += '<p class="links">' + " · ".join(d.link("/campaigns", title, theme, campaign=campaign, section=k)
                                              for k, title in SECTIONS.items()) + "</p>"
    body += d.cards([("Concursos", manifest["contests"]), ("Última data", manifest["last_date"]),
                     ("Hashes internos", manifest["total_internal_checksums"])])
    body += d.panel("Base congelada", "<p>SHA-256 do conjunto: <code>" + d.esc(manifest["dataset_sha256"])
                    + "</code></p>" + d.link("/history", "Consultar histórico local (pode ser mais recente)", theme))
    def cp(name, title, headers=None, sort=None):
        return csv_panel(campaign, name, title, theme, headers, sort)
    def fp(name, title):
        return figure(campaign, name, theme, title)
    if section == "overview":
        body += d.panel("Principais resultados", d.table(["Área", "Conclusão"], [
            ("Inferência", "Uniformidade rejeitada no histórico; Holm 0,01032"),
            ("ML", "Nenhum dos nove modelos alternativos superou uniforme"),
            ("Backtesting", "Nenhuma vantagem estatística demonstrada"),
            ("Otimização", "Cobertura ótima MILP na instância de 60 dezenas e 300 candidatos"),
            ("HPC", "CUDA, C/C++ e OpenMP: histogramas exatos concordantes"),
            ("Pendências", "MPI físico, validação oficial independente, finanças e validação prospectiva")]))
        body += d.note("Os dados e figuras são derivados dos relatórios de dezembro de 2026, não recalculados sobre o banco local. Um teste global de uniformidade não comprova previsão, fraude ou lucro.")
    elif section == "statistics":
        body += fp("frequencies.svg", "Frequências históricas")
        body += cp("frequencies.csv", "Todas as dezenas", ["Dezena", "Ocorrências", "Esperado"])
        body += cp("inference.csv", "Testes globais", ["Teste", "Estatística", "p", "Holm"])
        body += cp("number_tests_top6.csv", "Seis menores p individuais")
        body += fp("patterns.svg", "Interseções consecutivas")
        body += cp("patterns.csv", "Padrões")
        body += cp("temporal.csv", "Contagens em três períodos exploratórios")
    elif section == "backtest":
        body += fp("backtest.svg", "Diferença pareada de acertos")
        body += cp("evaluation.csv", "464.400 jogos simulados; seis estratégias")
        body += d.note("IC por blocos incluem zero. Sementes compartilham os concursos.")
    elif section == "ml":
        sort = params.get("sort", "brier")
        if sort not in ("brier", "log_loss"):
            raise ValueError("Ordenação inválida")
        body += d.panel("Ordenar por", " · ".join(d.link("/campaigns", label, theme, campaign=campaign, section=section, sort=key)
                       for key, label in (("brier", "Brier"), ("log_loss", "Log Loss"))))
        body += fp("ml-brier.svg", "Diferença de Brier")
        body += fp("ml-logloss.svg", "Diferença de Log Loss")
        body += cp("ml.csv", "Comparação dos dez modelos (menor erro é melhor)", sort=sort)
        body += cp("cpu_gpu_ml.csv", "CPU versus CUDA — Brier")
        models = read_csv(campaign, "calibration.csv")
        model = params.get("model", "uniform")
        choices = sorted({r["model"] for r in models})
        if model not in choices:
            raise ValueError("Modelo inválido")
        body += d.panel("Selecionar calibração", " · ".join(d.link("/campaigns", m, theme, campaign=campaign,
                       section=section, sort=sort, model=m) for m in choices))
        body += d.panel("Calibração — " + model, d.table(["N", "Probabilidade média", "Frequência observada"],
                        [(r["count"], r["mean_probability"], r["observed_frequency"])
                         for r in models if r["model"] == model])
                        + d.link("/campaign/data", "Baixar todos os bins", theme, campaign=campaign, name="calibration.csv"))
        body += d.note("IC pontuais, não ajustados em conjunto. Probabilidades marginais não definem uma distribuição conjunta de jogos.")
    elif section == "optimization":
        body += fp("optimization-12.svg", "Comparação no universo reduzido")
        body += cp("optimization.csv", "Cobertura por universo e método")
        body += d.note("MILP reduzido encerrou no limite de tempo, sem certificado de ótimo.")
    elif section == "hpc":
        body += fp("hpc-wall.svg", "Tempo total de 100 milhões de simulações")
        body += cp("hpc.csv", "Todos os tempos consolidados")
        body += fp("openmp.svg", "Escalabilidade OpenMP")
        body += cp("openmp.csv", "Speedup e eficiência")
        body += cp("histograms.csv", "Validação matemática")
    elif section == "anomalies":
        body += fp("anomaly.svg", "Cinco maiores escores exploratórios")
        body += cp("anomalies_top5.csv", "Anomalias históricas")
        body += d.note("Escores calculados após observar o resultado. Não são valores-p ou sinais de fraude.")
    elif section == "portfolio":
        body += cp("portfolio.csv", "Seis jogos registrados em 12/12/2026")
        body += cp("milp_pool.csv", "Carteira MILP original")
        total = math.comb(60, 6)
        body += d.panel("Eventos exatos sob uniformidade", d.table(["Evento", "Resultados", "Probabilidade (%)"],
                        [(label, n, f"{100*n/total:.9f}") for label, n in
                         (("≥4", 130740), ("≥5", 1950), ("6", 6))]))
        body += d.note("Arquivo histórico, não recomendação de aposta ou previsão. Seis jogos distintos quaisquer têm a mesma chance de sena sob sorteio uniforme.")
    else:
        body += d.panel("Arquivos originais", d.table(["ZIP", "SHA-256", "Hashes internos", "Commit"],
                  [(r["filename"], r["sha256"], r["internal_checksums"], r["commit"]) for r in manifest["archives"]])
                  + d.link("/campaign/manifest", "Baixar manifesto", theme, campaign=campaign))
        body += d.note("O manifesto identifica os originais; não garante que os ZIPs estejam publicados. Consulte os documentos REPRODUCIBILITY.md e PORTFOLIO.md no checkout. Nenhum log privado ou ZIP bruto é exposto pelo dashboard.")
    return body
