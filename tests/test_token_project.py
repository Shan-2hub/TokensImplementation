from pathlib import Path
import pytest
from fakes import ByteEncoding
from token_lab.core import count_with_encoder
from token_lab.costs import estimate_cost,estimate_prompt_cost
from token_lab.truncation import truncate_with_encoder
from token_lab.chunking import chunk_with_encoder,ChunkLimitExceeded
from token_lab.guardrails import (enforce_token_budget,TokenBudgetExceeded,run_bounded_steps,
    StepLimitExceeded,TransientRequestError,retry_with_backoff,validate_api_payload,
    OutputValidationError,quarantine_failure)
ENC=ByteEncoding()

def test_count_success(): assert count_with_encoder("hello",ENC)==5
def test_count_failure(): 
    with pytest.raises(TypeError): count_with_encoder(123,ENC)
def test_cost_success(): assert estimate_cost("gpt-4o-mini",1000000,1000000)==pytest.approx(.75)
def test_cost_unknown_model():
    with pytest.raises(ValueError): estimate_cost("unknown",2,2)
def test_cost_negative_input():
    with pytest.raises(ValueError): estimate_cost("gpt-4o-mini",-1,0)
def test_prompt_cost_count(monkeypatch):
    monkeypatch.setattr("token_lab.costs.get_encoding",lambda _name:ENC)
    assert estimate_prompt_cost("gpt-4o-mini","abc",10)["input_tokens"]==3
def test_prompt_cost_invalid_type():
    with pytest.raises(TypeError): estimate_prompt_cost("gpt-4o-mini",123,10)
def test_truncate_utf8_and_budget():
    text="Aதமிழ்B日本語C"; result=truncate_with_encoder(text,9,ENC)
    assert result.encode().decode()==result and len(ENC.encode(result))<=9 and text.startswith(result)
def test_truncate_zero(): assert truncate_with_encoder("hello",0,ENC)==""
def test_truncate_negative():
    with pytest.raises(ValueError): truncate_with_encoder("hello",-1,ENC)
def test_chunk_size_cap():
    parts=chunk_with_encoder("one two three four five six seven eight nine ten",12,3,ENC)
    assert parts and all(p.token_count<=12 for p in parts)
def test_chunk_overlap():
    parts=chunk_with_encoder("abcdefghijklmnopqrstuvwxyz",10,3,ENC)
    assert len(parts)>1 and parts[1].start_token<parts[0].end_token
def test_chunk_bad_overlap():
    with pytest.raises(ValueError): chunk_with_encoder("abc",10,10,ENC)
def test_chunk_step_limit():
    with pytest.raises(ChunkLimitExceeded): chunk_with_encoder("abcdefghijklmnopqrstuvwxyz"*10,10,2,ENC,max_chunks=1)
def test_budget_guard():
    enforce_token_budget(10,10)
    with pytest.raises(TokenBudgetExceeded): enforce_token_budget(11,10)
def test_step_limit_guard():
    with pytest.raises(StepLimitExceeded): run_bounded_steps(lambda i:i,3)
def test_retry_guard():
    state={"n":0}; delays=[]
    def flaky():
        state["n"]+=1
        if state["n"]<3: raise TransientRequestError("temporary")
        return "ok"
    assert retry_with_backoff(flaky,max_attempts=3,sleep=delays.append)=="ok"
    assert delays==[.25,.5]
def test_retry_attempts_capped():
    with pytest.raises(TransientRequestError):
        retry_with_backoff(lambda:(_ for _ in ()).throw(TransientRequestError("x")),max_attempts=2,sleep=lambda _:None)
def test_api_payload_validation():
    payload={"usage":{"prompt_tokens":3,"completion_tokens":2,"total_tokens":5},"choices":[{"message":{"content":"ok"}}]}
    assert validate_api_payload(payload)==payload
def test_api_payload_invalid():
    with pytest.raises(OutputValidationError): validate_api_payload({"usage":{"prompt_tokens":-1},"choices":[]})
def test_quarantine_no_raw_output(tmp_path:Path):
    secret="private output"; path=quarantine_failure({"content":secret},"invalid",tmp_path)
    saved=path.read_text()
    assert "QUARANTINED" in saved and secret not in saved and '"raw_payload_stored": false' in saved
def test_real_tiktoken_three_encodings():
    tiktoken=pytest.importorskip("tiktoken")
    from token_lab.core import SUPPORTED_ENCODINGS
    counts={name:len(tiktoken.get_encoding(name).encode("Agents budget tokens before they spend them.")) for name in SUPPORTED_ENCODINGS}
    assert counts=={"o200k_base":8,"cl100k_base":8,"p50k_base":9}
