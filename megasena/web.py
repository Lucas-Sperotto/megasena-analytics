"""Read-only loopback dashboard; no public exposure by default."""
import html
import json
from contextlib import closing
from http.server import BaseHTTPRequestHandler, HTTPServer
from .data import connect, load
from .analysis import describe

def serve(path,port):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path not in ("/","/healthz"):
                self.send_error(404); return
            if self.path == "/healthz":
                body = b"ok"; status = 200
            else:
                try:
                    with closing(connect(path)) as db:
                        rows = load(db)
                    stats = describe([r[2] for r in rows])
                    bars = "".join(f'<div><span>{n:02d}</span><meter min="0" max="{max(stats["frequencies"].values())}" value="{v}"></meter> {v}</div>' for n,v in stats["frequencies"].items())
                    detail = html.escape(json.dumps({k:v for k,v in stats.items() if k!="frequencies"},ensure_ascii=False,indent=2))
                    content = f"<h2>{len(rows)} concursos — último {rows[-1][0]}</h2>{bars}<h2>Estatísticas</h2><pre>{detail}</pre>"
                    status = 200
                except (ValueError,OSError) as exc:
                    content = "<p>"+html.escape(str(exc))+"</p>"; status = 503
                body = ('<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Mega-Sena Analytics</title><style>body{font:16px system-ui;max-width:900px;margin:2em auto;padding:1em}meter{width:55%;margin:0 1em}pre{overflow:auto;background:#eee;padding:1em}</style><h1>Mega-Sena Analytics</h1><p>Laboratório científico. Frequência histórica não implica previsão. GPL-3.0, sem garantia.</p>'+content+'</html>').encode()
            self.send_response(status)
            self.send_header("Content-Type","text/plain" if self.path=="/healthz" else "text/html; charset=utf-8")
            self.send_header("X-Content-Type-Options","nosniff")
            self.send_header("Content-Length",str(len(body)))
            self.end_headers(); self.wfile.write(body)
    print(f"Dashboard em http://127.0.0.1:{port}",flush=True)
    HTTPServer(("127.0.0.1",port),Handler).serve_forever()
