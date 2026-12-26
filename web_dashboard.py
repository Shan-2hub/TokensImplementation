from __future__ import annotations
import json,os
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
ROOT=Path(__file__).resolve().parent
SUMMARY=ROOT/"reports"/"local_run_summary.json"
CHART=ROOT/"reports"/"tokens_vs_characters.png"
HTML="""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Token Implementation Lab</title><style>
body{margin:0;background:#091322;color:#eef5ff;font:16px system-ui}main{max-width:1000px;margin:auto;padding:42px 22px}h1{font-size:48px;line-height:1.05}.muted{color:#a8b8ce}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:12px;margin:28px 0}.card{padding:18px;background:#13243a;border:1px solid #2b405e;border-radius:14px}.big{font-size:30px;font-weight:800}a{color:#7ccfbe}button{padding:10px 15px;background:#69dfc6;border:0;border-radius:8px;font-weight:800;cursor:pointer}pre{white-space:pre-wrap;background:#06101d;padding:16px;border-radius:10px;overflow-wrap:anywhere}</style></head><body><main><p style="color:#69dfc6">TOPIC 1 · IMPLEMENT TOKENS IN CODE</p><h1>Token Implementation Lab</h1><p class="muted">Local token measurement, request cost estimation, safe truncation, overlapping chunking and character comparison.</p><div class="grid"><div class="card"><div class="big">16/16</div><div class="muted">Submitted Windows tests</div></div><div class="card"><div class="big">50,000</div><div class="muted">Words chunked</div></div><div class="card"><div class="big">105</div><div class="muted">Overlapping chunks</div></div><div class="card"><div class="big">800</div><div class="muted">Maximum chunk tokens</div></div></div><h2>Core deliverables</h2><div class="grid"><div class="card">Three real tiktoken encodings</div><div class="card">USD input/output cost estimator</div><div class="card">UTF-8-safe token-boundary truncation</div><div class="card">50k-word token-bounded chunker</div><div class="card">English, Python and Tamil comparison</div><div class="card">Timeout, retries, budgets and validation</div></div><p><a href="/reports/tokens_vs_characters.png">Open generated comparison chart</a></p><button onclick="load()">View run evidence</button><pre id="out">Press the button to load JSON evidence.</pre><p class="muted">This is a read-only assessment showcase. Optional live API comparison was not run and requires OPENAI_API_KEY in the environment.</p></main><script>async function load(){let x=document.getElementById('out');x.textContent='Loading...';try{let r=await fetch('/api/results');x.textContent=JSON.stringify(await r.json(),null,2)}catch(e){x.textContent=e.message}}</script></body></html>"""

def summary():
    try:return json.loads(SUMMARY.read_text(encoding="utf-8"))
    except Exception:return {"status":"evidence_unavailable","hint":"Run scripts/run_all.py to generate summary."}
class Handler(BaseHTTPRequestHandler):
    def send(self,status,body,ctype):
        self.send_response(status);self.send_header("Content-Type",ctype);self.send_header("Content-Length",str(len(body)));self.send_header("Cache-Control","no-store");self.end_headers()
        try:self.wfile.write(body)
        except (BrokenPipeError,ConnectionResetError,ConnectionAbortedError):pass
    def do_GET(self):
        if self.path in ("/","/index.html"):self.send(200,HTML.encode(),"text/html; charset=utf-8")
        elif self.path=="/healthz":self.send(200,b'{"status":"ok","service":"token-implementation-lab"}',"application/json")
        elif self.path=="/api/results":self.send(200,json.dumps(summary(),indent=2).encode(),"application/json")
        elif self.path=="/reports/tokens_vs_characters.png" and CHART.is_file():self.send(200,CHART.read_bytes(),"image/png")
        else:self.send(404,b'{"error":"not_found"}',"application/json")
    def log_message(self,fmt,*args):print(fmt%args)
if __name__=="__main__":
    port=int(os.environ.get("PORT","10000")); print(f"Dashboard listening on port {port}")
    ThreadingHTTPServer(("0.0.0.0",port),Handler).serve_forever()
