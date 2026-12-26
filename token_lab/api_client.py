from __future__ import annotations
import json, os, time, urllib.error, urllib.request
from pathlib import Path
from typing import Any, Callable
from .core import get_encoding
from .costs import PRICE_TABLE_USD_PER_MILLION, estimate_cost
from .guardrails import (OutputValidationError,TransientRequestError,enforce_token_budget,
                         quarantine_failure,retry_with_backoff,validate_api_payload)
TRANSIENT_HTTP_STATUSES={408,409,429,500,502,503,504}

def live_chat_completion(prompt:str,*,model:str="gpt-4o-mini",max_output_tokens:int=200,
                         max_input_tokens:int=8000,timeout_seconds:float=20,max_attempts:int=3,
                         quarantine_dir:str|Path="traces/quarantine",
                         opener:Callable[...,Any]=urllib.request.urlopen,
                         sleep:Callable[[float],None]=time.sleep)->dict[str,Any]:
    key=os.environ.get("OPENAI_API_KEY")
    if not key: raise RuntimeError("OPENAI_API_KEY is not set in the environment")
    if not isinstance(prompt,str) or not prompt.strip(): raise ValueError("prompt must be non-empty")
    if model not in PRICE_TABLE_USD_PER_MILLION: raise ValueError("No configured price entry for model")
    if max_output_tokens<=0 or max_input_tokens<=0 or timeout_seconds<=0: raise ValueError("budgets and timeout must be positive")
    enc=get_encoding("o200k_base"); local_in=len(enc.encode(prompt)); enforce_token_budget(local_in,max_input_tokens)
    body=json.dumps({"model":model,"messages":[{"role":"user","content":prompt}],
                     "max_completion_tokens":max_output_tokens,"temperature":0}).encode()
    req=urllib.request.Request("https://api.openai.com/v1/chat/completions",data=body,
        headers={"Authorization":f"Bearer {key}","Content-Type":"application/json"},method="POST")
    def send():
        try:
            with opener(req,timeout=timeout_seconds) as response: parsed=json.loads(response.read().decode("utf-8"))
            return validate_api_payload(parsed)
        except urllib.error.HTTPError as exc:
            if exc.code in TRANSIENT_HTTP_STATUSES: raise TransientRequestError(f"transient HTTP {exc.code}") from exc
            raise RuntimeError(f"API request failed with HTTP {exc.code}") from exc
        except (urllib.error.URLError,TimeoutError) as exc: raise TransientRequestError(type(exc).__name__) from exc
        except (UnicodeDecodeError,json.JSONDecodeError,OutputValidationError) as exc:
            quarantine_failure({"response_type":type(exc).__name__},str(exc),quarantine_dir)
            raise RuntimeError(f"API response quarantined: {type(exc).__name__}") from exc
    events=[]
    payload=retry_with_backoff(send,max_attempts=max_attempts,sleep=sleep,
        on_retry=lambda a,d,e:events.append({"attempt":a,"delay_seconds":d,"reason":str(e)}))
    usage=payload["usage"]; output=payload["choices"][0]["message"]["content"]
    local_out=len(enc.encode(output))
    if local_out>max_output_tokens:
        quarantine_failure({"response_length":len(output)},"output exceeded local token budget",quarantine_dir)
        raise RuntimeError("API output exceeded the configured token budget")
    return {"model":model,"local_input_tokens":local_in,"api_prompt_tokens":usage["prompt_tokens"],
        "input_delta_tokens":usage["prompt_tokens"]-local_in,"local_output_tokens":local_out,
        "api_completion_tokens":usage["completion_tokens"],"output_delta_tokens":usage["completion_tokens"]-local_out,
        "api_total_tokens":usage["total_tokens"],
        "estimated_cost_usd_from_api_usage":estimate_cost(model,usage["prompt_tokens"],usage["completion_tokens"]),
        "retry_events":events,"note":"Provider prompt usage can include chat-message framing."}
