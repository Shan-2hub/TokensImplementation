from __future__ import annotations
import hashlib, json, time
from pathlib import Path
from typing import Any, Callable, TypeVar
T=TypeVar("T")

class TokenBudgetExceeded(ValueError): pass
class StepLimitExceeded(RuntimeError): pass
class TransientRequestError(RuntimeError): pass
class OutputValidationError(ValueError): pass

def enforce_token_budget(requested_tokens:int,maximum_tokens:int)->None:
    if any(isinstance(v,bool) or not isinstance(v,int) or v<0 for v in (requested_tokens,maximum_tokens)):
        raise ValueError("token counts and budget must be non-negative integers")
    if requested_tokens>maximum_tokens:
        raise TokenBudgetExceeded(f"BUDGET_REJECTED: request={requested_tokens} tokens exceeds maximum={maximum_tokens}")

def run_bounded_steps(step:Callable[[int],T],max_steps:int)->list[T]:
    if isinstance(max_steps,bool) or not isinstance(max_steps,int) or max_steps<=0: raise ValueError("max_steps must be positive")
    results=[step(i) for i in range(max_steps)]
    raise StepLimitExceeded(f"STEP_LIMIT: stopped after max_steps={max_steps}")

def retry_with_backoff(operation:Callable[[],T],*,max_attempts:int=3,base_delay_seconds:float=.25,
                       max_delay_seconds:float=2.0,sleep:Callable[[float],None]=time.sleep,
                       on_retry:Callable[[int,float,Exception],None]|None=None)->T:
    if isinstance(max_attempts,bool) or not isinstance(max_attempts,int) or not 1<=max_attempts<=5:
        raise ValueError("max_attempts must be between 1 and 5")
    for attempt in range(1,max_attempts+1):
        try: return operation()
        except TransientRequestError as exc:
            if attempt==max_attempts: raise
            delay=min(base_delay_seconds*2**(attempt-1),max_delay_seconds)
            if on_retry: on_retry(attempt,delay,exc)
            sleep(delay)
    raise RuntimeError("unreachable retry state")

def validate_api_payload(payload:Any)->dict[str,Any]:
    if not isinstance(payload,dict): raise OutputValidationError("response must be a JSON object")
    usage=payload.get("usage")
    if not isinstance(usage,dict): raise OutputValidationError("response is missing usage object")
    for key in ("prompt_tokens","completion_tokens","total_tokens"):
        value=usage.get(key)
        if isinstance(value,bool) or not isinstance(value,int) or value<0:
            raise OutputValidationError(f"usage.{key} must be a non-negative integer")
    if usage["total_tokens"]<usage["prompt_tokens"]+usage["completion_tokens"]:
        raise OutputValidationError("usage.total_tokens is smaller than input plus output")
    choices=payload.get("choices")
    if not isinstance(choices,list) or not choices or not isinstance(choices[0],dict):
        raise OutputValidationError("response choices are missing or malformed")
    message=choices[0].get("message")
    if not isinstance(message,dict) or not isinstance(message.get("content"),str):
        raise OutputValidationError("response message content must be text")
    return payload

def quarantine_failure(payload:Any,reason:str,directory:str|Path)->Path:
    directory=Path(directory); directory.mkdir(parents=True,exist_ok=True)
    digest=hashlib.sha256(json.dumps(payload,sort_keys=True,default=str).encode()).hexdigest()
    path=directory/"invalid_output_quarantined.json"
    path.write_text(json.dumps({"status":"QUARANTINED","reason":reason,"payload_sha256":digest,
                                "raw_payload_stored":False},indent=2),encoding="utf-8")
    return path
