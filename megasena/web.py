"""Read-only loopback server. Never starts experiments or mutates the database."""
import sqlite3
import re
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import urlsplit,parse_qs
from . import dashboard as d
from . import campaigns as c

def make_server(path,port=8766,reports="reports"):
    class Handler(BaseHTTPRequestHandler):
        def reply(self,status,body,ctype="text/html; charset=utf-8",attachment=None):
            if isinstance(body,str): body=body.encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type",ctype)
            self.send_header("X-Content-Type-Options","nosniff")
            self.send_header("X-Frame-Options","DENY")
            self.send_header("Referrer-Policy","no-referrer")
            self.send_header("Content-Security-Policy","default-src 'none'; style-src 'unsafe-inline'; img-src 'self'; form-action 'self'; frame-ancestors 'none'; base-uri 'none'")
            self.send_header("Cache-Control","no-store")
            if attachment: self.send_header("Content-Disposition",f'attachment; filename="{attachment}"')
            self.send_header("Content-Length",str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        def do_GET(self):
            if not re.fullmatch(r"(?:127\.0\.0\.1|localhost)(?::[0-9]{1,5})?",self.headers.get("Host",""),re.IGNORECASE):
                self.reply(403,"Host inválido","text/plain; charset=utf-8"); return
            if len(self.path)>2048:
                self.reply(414,"URL longa","text/plain; charset=utf-8"); return
            try:
                u=urlsplit(self.path)
                params={k:v[0] for k,v in parse_qs(u.query,max_num_fields=12).items()}
            except ValueError:
                self.reply(400,"Consulta inválida","text/plain; charset=utf-8"); return
            theme=params.get("theme","auto")
            if theme not in ("auto","light","dark"): theme="auto"
            def page(title,body,status=200):
                # Retain only expected query keys in theme links; do not duplicate reserved args.
                allowed={k:v for k,v in params.items() if k in ("name","number","page","mode","campaign","section","sort","model")}
                self.reply(status,d.layout(title,body,theme,u.path,allowed))
            if u.path=="/healthz":
                self.reply(200,"ok","text/plain; charset=utf-8"); return
            try:
                if u.path=="/campaigns":
                    page("Campanhas científicas",c.view(params,theme)); return
                if u.path in ("/campaign/figure","/campaign/data","/campaign/manifest"):
                    campaign=params.get("campaign","")
                    name=params.get("name","")
                    if u.path=="/campaign/figure":
                        self.reply(200,c.asset(campaign,"figures",name),"image/svg+xml"); return
                    if u.path=="/campaign/data":
                        self.reply(200,c.asset(campaign,"data",name),"text/csv; charset=utf-8",name); return
                    self.reply(200,c.asset(campaign,"","evidence-manifest.json"),"application/json; charset=utf-8","evidence-manifest.json"); return
                if u.path=="/reports":
                    names=d.report_names(reports)
                    body=d.panel("Relatórios locais",'<ul>'+''.join('<li>'+d.link("/report",name,theme,name=name)+'</li>' for name in names)+'</ul>' if names else d.note("Nenhum relatório JSON disponível. Execute os experimentos pela CLI e salve em reports/."))
                    page("Experimentos",body); return
                if u.path in ("/report","/export/report.json"):
                    name=params.get("name",""); raw=d.report_bytes(reports,name); report=d.report_data(raw)
                    if u.path.startswith("/export/"):
                        self.reply(200,raw,"application/json; charset=utf-8",name); return
                    page(d.report_type(report),d.panel(name,d.link("/export/report.json","Baixar JSON original",theme,name=name))+d.report_view(report)); return
                if u.path not in ("/","/history","/statistics","/matrix","/export/draws.csv"):
                    page("Não encontrado",d.note("Rota inexistente."),404); return
                rows=d.read_draws(path)
                if u.path=="/export/draws.csv":
                    self.reply(200,d.csv_bytes(rows),"text/csv; charset=utf-8","draws.csv"); return
                if u.path=="/": page("Visão geral",d.overview(rows,theme))
                elif u.path=="/history": page("Histórico",d.history_page(rows,params,theme))
                elif u.path=="/statistics": page("Estatística descritiva",d.statistics_page(rows))
                else:
                    switch=d.link("/matrix","Coocorrência",theme,mode="count")+" · "+d.link("/matrix","Correlação phi",theme,mode="phi")
                    page("Associações",switch+d.matrix_page(rows,params.get("mode","count")))
            except FileNotFoundError:
                page("Não encontrado",d.note("Relatório inexistente."),404)
            except sqlite3.Error:
                page("Base indisponível",d.note("Não foi possível abrir a base em modo somente leitura. Execute a coleta pela CLI."),503)
            except (ValueError,TypeError,KeyError,AttributeError,IndexError,OverflowError,RecursionError):
                page("Dados inválidos",d.note("Histórico incompleto, filtro inválido ou relatório incompatível. Verifique os dados pela CLI."),400)
            except OSError:
                page("Recurso indisponível",d.note("Falha ao ler recurso local."),503)
        def do_POST(self):
            self.reply(405,"Somente leitura","text/plain; charset=utf-8")
    class LocalServer(HTTPServer):
        def get_request(self):
            sock,addr=super().get_request()
            sock.settimeout(10)
            return sock,addr
    return LocalServer(("127.0.0.1",port),Handler)

def serve(path,port,reports="reports"):
    with make_server(path,port,reports) as server:
        print(f"Dashboard em http://127.0.0.1:{server.server_port}",flush=True)
        server.serve_forever()
