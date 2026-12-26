from __future__ import annotations
import json,sys,time,threading,urllib.request,urllib.error
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT))
from token_lab.guardrails import (StepLimitExceeded,TransientRequestError,TokenBudgetExceeded,
    OutputValidationError,run_bounded_steps,retry_with_backoff,enforce_token_budget,
    validate_api_payload,quarantine_failure)

def main():
    out={}
    try: run_bounded_steps(lambda i:i,3)
    except StepLimitExceeded as e: out["step_limit"]={"status":"STOPPED","message":str(e)}
    class Slow(BaseHTTPRequestHandler):
        def do_GET(self):
            time.sleep(.2); self.send_response(200); self.end_headers()
            try:self.wfile.write(b"late")
            except (BrokenPipeError,ConnectionResetError,ConnectionAbortedError):pass
        def log_message(self,*a):pass
    server=ThreadingHTTPServer(("127.0.0.1",0),Slow); thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
    start=time.perf_counter()
    try:
        try: urllib.request.urlopen(f"http://127.0.0.1:{server.server_port}/",timeout=.05).read()
        except (urllib.error.URLError,TimeoutError) as e: out["timeout"]={"status":"TIMEOUT_FIRED","elapsed_ms":round((time.perf_counter()-start)*1000,3),"exception":type(e).__name__}
    finally: server.shutdown();server.server_close();thread.join(1)
    attempts={"n":0}; delays=[]
    def flaky():
        attempts["n"]+=1
        if attempts["n"]<3: raise TransientRequestError("controlled transient failure")
        return "success after retry"
    result=retry_with_backoff(flaky,max_attempts=3,sleep=delays.append)
    out["retry"]={"status":"RECOVERED","attempts":attempts["n"],"delays":delays,"result":result}
    try: enforce_token_budget(101,100)
    except TokenBudgetExceeded as e: out["token_budget"]={"status":"REJECTED","message":str(e)}
    try: validate_api_payload({"usage":{"prompt_tokens":-1},"choices":[]})
    except OutputValidationError as e:
        p=quarantine_failure({"usage":{"prompt_tokens":-1}},str(e),ROOT/"traces"/"quarantine")
        out["output_validation"]={"status":"QUARANTINED","reason":str(e),"raw_payload_stored":False,"file":str(p.relative_to(ROOT))}
    trace=ROOT/"traces";trace.mkdir(exist_ok=True)
    (trace/"guardrail_checks.json").write_text(json.dumps(out,indent=2),encoding="utf-8")
    print(json.dumps(out,indent=2))
    return 0
if __name__=="__main__":raise SystemExit(main())
