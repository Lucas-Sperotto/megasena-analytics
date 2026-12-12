"""Read-only scientific dashboard: local data and previously computed reports."""
import csv
import html
import io
import json
import math
import os
import stat
import re
import sqlite3
from collections import Counter
from contextlib import closing
from itertools import combinations
from pathlib import Path
from urllib.parse import urlencode
from .data import load
from .analysis import describe

MAX_REPORT=24*1024*1024
REPORT_NAME=re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,119}\.json\Z")
NAV=(("/","Visão geral"),("/history","Histórico"),("/statistics","Estatística"),
     ("/matrix","Associações"),("/reports","Experimentos"),("/campaigns","Campanhas"))
STYLE="""
:root{color-scheme:light dark;--bg:#f3f7f7;--panel:#fff;--text:#132b32;--muted:#52656b;--line:#d7e1e3;--accent:#08775f}
@media(prefers-color-scheme:dark){:root{--bg:#101a20;--panel:#17252d;--text:#e6f1f1;--muted:#a0b6bd;--line:#354951;--accent:#6de1bb}}
html[data-theme=light]{color-scheme:light;--bg:#f3f7f7;--panel:#fff;--text:#132b32;--muted:#52656b;--line:#d7e1e3;--accent:#08775f}
html[data-theme=dark]{color-scheme:dark;--bg:#101a20;--panel:#17252d;--text:#e6f1f1;--muted:#a0b6bd;--line:#354951;--accent:#6de1bb}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--text);font:15px/1.55 system-ui,sans-serif}a{color:var(--accent)}header{background:var(--panel);border-bottom:1px solid var(--line);padding:1rem 3vw}header h1{margin:0;font-size:1.5rem}nav{display:flex;gap:1rem;flex-wrap:wrap;margin:.8rem 0}main{max-width:1250px;margin:auto;padding:1.5rem 3vw}footer{padding:1.5rem 3vw;color:var(--muted);border-top:1px solid var(--line)}h2{font-size:1.45rem}h3{margin:.5rem 0}.muted{color:var(--muted)}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(155px,1fr));gap:1rem}.panel{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:1rem;margin-bottom:1rem}.metric{font-size:1.8rem;font-weight:700}.scroll{overflow:auto}table{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums}th,td{text-align:left;padding:.55rem;border-bottom:1px solid var(--line);white-space:nowrap}th{font-size:.85rem;color:var(--muted)}.heat{display:grid;grid-template-columns:repeat(10,1fr);gap:5px}.cell{text-align:center;padding:.6rem .15rem;border:1px solid var(--line);border-radius:6px}.cell strong{display:block}.matrix th,.matrix td{text-align:center;padding:.28rem;font-size:.72rem}.matrix th{position:sticky;top:0;background:var(--panel)}.bar{display:flex;align-items:center;gap:.5rem;margin:.3rem 0}.bar label{min-width:5rem}.bar meter{width:100%;accent-color:var(--accent)}.bar span{min-width:3rem;text-align:right}button,input,select{font:inherit;padding:.4rem;border:1px solid var(--line);border-radius:5px}form{display:flex;flex-wrap:wrap;gap:.6rem;align-items:center}pre{overflow:auto;white-space:pre-wrap;overflow-wrap:anywhere}small{color:var(--muted)}.notice{border-left:3px solid var(--accent);padding:.7rem 1rem}.pill{display:inline-block;border:1px solid var(--line);border-radius:20px;padding:.1rem .55rem;margin:.1rem}.links{display:flex;gap:.8rem;flex-wrap:wrap}.report{overflow-wrap:anywhere}
@media(max-width:560px){.heat{grid-template-columns:repeat(5,1fr)}header h1{font-size:1.2rem}.metric{font-size:1.4rem}main{padding:1rem}}
"""

def esc(value):
    return html.escape(str(value),quote=True)

def fmt(value):
    if value is None: return "—"
    if isinstance(value,bool): return "Sim" if value else "Não"
    if isinstance(value,int): return f"{value:,}".replace(","," ")
    if isinstance(value,float): return f"{value:.6g}" if math.isfinite(value) else "—"
    if isinstance(value,(list,tuple)): return ", ".join(fmt(v) for v in value)
    return str(value)

def link(path,label,theme="auto",**query):
    if theme!="auto": query["theme"]=theme
    href=path+("?" + urlencode(query) if query else "")
    return f'<a href="{esc(href)}">{esc(label)}</a>'

def table(headers,rows,cls=""):
    head="".join(f"<th scope=\"col\">{esc(v)}</th>" for v in headers)
    body="".join("<tr>"+"".join(f"<td>{esc(fmt(v))}</td>" for v in row)+"</tr>" for row in rows)
    return f'<div class="scroll"><table class="{esc(cls)}"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'

def panel(title,body):
    return f'<section class="panel"><h3>{esc(title)}</h3>{body}</section>'

def cards(items):
    return '<div class="grid">'+''.join(f'<div class="panel"><small>{esc(k)}</small><div class="metric">{esc(fmt(v))}</div></div>' for k,v in items)+'</div>'

def bars(items):
    items=list(items)
    maxv=max([float(v) for _,v in items]+[1.])
    return "".join(f'<div class="bar"><label>{esc(k)}</label><meter min="0" max="{maxv}" value="{max(0,float(v))}"></meter><span>{esc(fmt(v))}</span></div>' for k,v in items)

def note(text):
    return f'<p class="notice">{esc(text)}</p>'

def layout(title,content,theme="auto",path="/",query=None):
    theme=theme if theme in ("auto","light","dark") else "auto"
    query={k:v for k,v in (query or {}).items() if k!="theme"}
    navigation=" ".join(link(p,n,theme) for p,n in NAV)
    themes=" ".join(link(path,n,theme=t,**query) for t,n in (("auto","Sistema"),("light","Claro"),("dark","Escuro")))
    return ('<!doctype html><html lang="pt-BR" data-theme="'+theme+'"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1"><title>'+esc(title)+
            ' | Mega-Sena Analytics</title><style>'+STYLE+'</style></head><body><header>'
            '<h1>Mega-Sena Analytics <small>Laboratório científico</small></h1><nav aria-label="Principal">'+navigation+
            '</nav><div class="links" aria-label="Tema">'+themes+'</div></header><main><h2>'+esc(title)+'</h2>'+content+
            '</main><footer>GPL-3.0 · Sem garantia · Não é um serviço de apostas. Resultados históricos e modelos não comprovam previsão.</footer></body></html>')

def read_draws(db_path):
    uri=Path(db_path).resolve().as_uri()+"?mode=ro"
    with closing(sqlite3.connect(uri,uri=True,timeout=5)) as db:
        db.execute("PRAGMA query_only=ON")
        return load(db)

def history_page(rows,params,theme):
    number=params.get("number","")
    try:
        n=int(number) if number else None
        page=int(params.get("page","1"))
    except ValueError as exc: raise ValueError("Filtro inválido") from exc
    if (n is not None and not 1<=n<=60) or not 1<=page<=100000:
        raise ValueError("Filtro fora dos limites")
    filtered=[r for r in reversed(rows) if n is None or n in r[2]]
    size=50; pages=max(1,math.ceil(len(filtered)/size)); page=min(page,pages)
    form=f'<form action="/history"><label>Dezena <input name="number" type="number" min="1" max="60" value="{esc(number)}"></label><input type="hidden" name="theme" value="{esc(theme)}"><button>Filtrar</button></form>'
    nav=f'<p>Página {page} de {pages} · {len(filtered)} concursos</p>'
    if page>1: nav+=link("/history","Anterior",theme,page=page-1,number=number)+" "
    if page<pages: nav+=link("/history","Próxima",theme,page=page+1,number=number)
    return panel("Concursos",form+nav+table(["Concurso","Data","Dezenas"],filtered[(page-1)*size:page*size])+nav)+link("/export/draws.csv","Exportar histórico completo CSV",theme)

def overview(rows,theme):
    hist=[r[2] for r in rows]
    stats=describe(hist)
    freq=stats["frequencies"]; high=max(freq.values())
    heat='<div class="heat">'+''.join(f'<div class="cell" style="background:color-mix(in srgb,var(--accent) {round(8+42*v/max(1,high))}%,var(--panel))"><strong>{n:02}</strong><small>{v}</small></div>' for n,v in freq.items())+'</div>'
    return cards([("Concursos",len(rows)),("Último concurso",rows[-1][0]),("Última data",rows[-1][1]),("Frequência esperada",len(rows)/10)])+panel("Último resultado",''.join(f'<span class="pill">{n:02}</span>' for n in rows[-1][2]))+panel("Mapa de frequência",heat+note("Frequência observada; cores não indicam probabilidade futura."))+panel("Dados",link("/history","Histórico",theme)+" · "+link("/statistics","Estatística",theme)+" · "+link("/reports","Relatórios locais",theme))

def statistics_page(rows):
    d=describe([r[2] for r in rows])
    return cards([("Média das somas",d["sum_mean"]),("Variância das somas",d["sum_variance"]),("Concursos",d["draws"])])+panel("Frequência e atraso por dezena",table(["Dezena","Observada","Esperada","Concursos desde ocorrência"],[(n,d["frequencies"][n],d["expected_per_number"],d["overdue"][n]) for n in range(1,61)]))+panel("Pares por concurso",bars(sorted(d["even_histogram"].items())))+panel("Repetição entre concursos",bars(sorted(d["previous_overlap"].items())))+panel("Distribuição das somas",bars(sorted(d["sum_histogram"].items())))+panel("Pares e trios mais frequentes",table(["Par","Ocorrências"],d["top_pairs"])+table(["Trio","Ocorrências"],d["top_triples"]))

def matrix_page(rows,mode="count"):
    if mode not in ("count","phi"): raise ValueError("Métrica inválida")
    n=len(rows); freq=Counter(x for _,_,d in rows for x in d)
    pairs=Counter(p for _,_,d in rows for p in combinations(d,2))
    maxv=max(pairs.values(),default=1)
    cells=[]
    for i in range(1,61):
        row=[f"<th scope=\"row\">{i:02}</th>"]
        for j in range(1,61):
            both=freq[i] if i==j else pairs[tuple(sorted((i,j)))]
            if mode=="phi":
                denom=math.sqrt(freq[i]*(n-freq[i])*freq[j]*(n-freq[j]))
                val=(n*both-freq[i]*freq[j])/denom if denom else None
                intensity=abs(val or 0); color="#0284c7" if (val or 0)>=0 else "#b45309"
                label=f"{val:.2f}" if val is not None else "—"
            else:
                intensity=min(1,both/max(1,maxv)); color="#0d9488"; label=str(both)
            row.append(f'<td style="background:color-mix(in srgb,{color} {round(60*intensity)}%,var(--panel))">{esc(label)}</td>')
        cells.append("<tr>"+"".join(row)+"</tr>")
    header="<tr><th>Dezena</th>"+"".join(f'<th scope="col">{j:02}</th>' for j in range(1,61))+"</tr>"
    return panel("Matriz 60 × 60",'<div class="scroll"><table class="matrix"><thead>'+header+'</thead><tbody>'+''.join(cells)+'</tbody></table></div>')+note("Coocorrência ou correlação phi entre indicadores binários. A seleção sem reposição gera dependência dentro do concurso; não é sinal de previsão.")

def report_names(directory):
    root=Path(directory)
    if not root.is_dir(): return []
    return sorted((p.name for p in root.iterdir() if REPORT_NAME.fullmatch(p.name) and p.is_file() and not p.is_symlink()),reverse=True)[:200]

def report_bytes(directory,name):
    if not REPORT_NAME.fullmatch(name): raise FileNotFoundError("Relatório inexistente")
    root=Path(directory).resolve(); path=root/name
    if path.is_symlink() or not path.is_file() or path.resolve().parent!=root: raise FileNotFoundError("Relatório inexistente")
    fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK)
    with os.fdopen(fd,"rb") as f:
        if not stat.S_ISREG(os.fstat(f.fileno()).st_mode): raise FileNotFoundError("Relatório inexistente")
        raw=f.read(MAX_REPORT+1)
    if len(raw)>MAX_REPORT: raise ValueError("Relatório excede 24 MiB")
    return raw

def report_data(raw):
    def reject(value): raise ValueError("Valor JSON não finito")
    data=json.loads(raw,parse_constant=reject)
    if not isinstance(data,dict): raise ValueError("Formato de relatório incompatível")
    return data

def report_type(d):
    if isinstance(d.get("models"),dict): return "Aprendizado de máquina"
    if isinstance(d.get("global_tests"),dict): return "Inferência estatística"
    if isinstance(d.get("strategies"),dict): return "Backtesting e risco"
    if isinstance(d.get("results"),dict) and "candidate_count" in d: return "Otimização combinatória"
    if isinstance(d.get("results"),dict) and "baseline" in d: return "HPC"
    if "backend" in d and "hits" in d: return "HPC individual"
    if "expected_roi" in d: return "Cenário econômico"
    if "scores" in d: return "Anomalias"
    if "frequencies" in d: return "Estatística descritiva"
    if "hits" in d and "trials" in d: return "Monte Carlo"
    return "Relatório JSON"

def report_view(d):
    kind=report_type(d)
    result=panel("Metadados",table(["Campo","Valor"],[(k,v) for k,v in d.items() if isinstance(v,(str,int,float,bool))][:30]))
    if kind=="Inferência estatística":
        result+=panel("Testes globais",table(["Teste","Estatística","p","Holm"],[(k,v.get("statistic"),v.get("p"),v.get("holm")) for k,v in d["global_tests"].items()]))
        for key in ("numbers","pairs"):
            if isinstance(d.get(key),list):
                result+=panel("Dezenas" if key=="numbers" else "Duplas (primeiras 100 por p)",table(["Item","Observado","Esperado","p","Holm","BH"],[(v.get("key"),v.get("count"),v.get("expected"),v.get("p"),v.get("holm"),v.get("bh_exploratory")) for v in sorted(d[key],key=lambda v:v.get("p",1))[:100]]))
    elif kind=="Backtesting e risco":
        result+=panel("Estratégias",table(["Modelo","Jogos simulados","Acertos médios","Taxa de concursos ≥4","ROI simulado"],[(k,v.get("tickets"),v.get("metrics",{}).get("mean_hits",{}).get("estimate"),v.get("metrics",{}).get("any4plus",{}).get("estimate"),v.get("financial",{}).get("roi")) for k,v in d["strategies"].items()]))
        for k,v in d["strategies"].items():
            paired=v.get("paired_vs_uniform",{})
            if paired: result+=panel(k+" — diferenças pareadas",table(["Métrica","Diferença","IC 95%"],[(m,r.get("difference"),r.get("ci95_block")) for m,r in paired.items()]))
    elif kind=="Otimização combinatória":
        result+=panel("Cobertura por método",table(["Método","Objetivo","Limite","Hamming médio","Jaccard médio"],[(k,v.get("objective"),v.get("objective_upper_bound"),v.get("mean_hamming"),v.get("mean_jaccard_distance")) for k,v in d["results"].items()]))
        for k,v in d["results"].items():
            result+=panel(k+" — subconjuntos",table(["Tamanho","Distintos","Universo","Redundância"],[(j,r.get("unique"),r.get("universe_subsets"),r.get("redundancy")) for j,r in v.get("coverage",{}).items()]))
            if v.get("exact_at_least_hits"): result+=panel(k+" — eventos exatos",table(["Acertos ≥","Resultados","Probabilidade"],[(j,r.get("outcomes"),r.get("probability")) for j,r in v["exact_at_least_hits"].items()]))
    elif kind=="HPC":
        result+=panel("Desempenho",table(["Backend","Mediana (s)","Wall (s)","Índices/s","Speedup entre backends","Speedup paralelo","Eficiência CPU"],[(k,v.get("median_seconds"),v.get("median_wall_seconds"),v.get("trials_per_second"),v.get("speedup_vs_baseline"),v.get("parallel_speedup"),v.get("cpu_efficiency") if "parallel_speedup" in v else None) for k,v in d["results"].items()]))
    elif kind=="Aprendizado de máquina":
        result+=panel("Erros probabilísticos",table(["Modelo","Brier","Log loss","Δ Brier"],[(k,v.get("metrics",{}).get("brier",{}).get("mean"),v.get("metrics",{}).get("log_loss",{}).get("mean"),v.get("metrics",{}).get("brier",{}).get("delta_vs_uniform")) for k,v in d["models"].items()]))
        for k,v in d["models"].items():
            result+=panel(k+" — calibração",table(["Limite inferior","Limite superior","N","Prob. média","Freq. observada"],[(r.get("lower"),r.get("upper"),r.get("count"),r.get("mean_probability"),r.get("observed_frequency")) for r in v.get("calibration",[])]))
    elif kind=="Anomalias":
        result+=panel("Indicadores exploratórios",table(["Concurso","Score"],[(v.get("contest"),v.get("anomaly_score")) for v in d["scores"][:100]]))
    elif kind=="Estatística descritiva":
        result+=panel("Frequências",table(["Dezena","Ocorrências"],d["frequencies"].items()))
    if isinstance(d.get("hits"),(dict,list)):
        h=d["hits"]; result+=panel("Histograma de acertos",bars(h.items() if isinstance(h,dict) else enumerate(h)))
    if d.get("notes") or d.get("note"): result+=note(fmt(d.get("notes",d.get("note"))))
    return result

def csv_bytes(rows):
    out=io.StringIO(newline="")
    w=csv.writer(out); w.writerow(["contest","date","n1","n2","n3","n4","n5","n6"])
    w.writerows((n,date,*nums) for n,date,nums in rows)
    return out.getvalue().encode("utf-8")
