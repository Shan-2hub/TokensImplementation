from __future__ import annotations
from typing import Any

def _character_boundary_token_indices(text: str, ids: list[int], enc: Any) -> list[int]:
    if not hasattr(enc, "decode_single_token_bytes"):
        raise TypeError("encoding must provide decode_single_token_bytes()")
    offsets=[0]; total=0
    for token_id in ids:
        total += len(enc.decode_single_token_bytes(token_id)); offsets.append(total)
    valid={0}; cursor=0
    for char in text:
        cursor += len(char.encode("utf-8")); valid.add(cursor)
    return [i for i, off in enumerate(offsets) if off in valid]

def truncate_with_encoder(text: str, budget: int, enc: Any) -> str:
    if not isinstance(text, str): raise TypeError("text must be a string")
    if isinstance(budget, bool) or not isinstance(budget, int) or budget < 0:
        raise ValueError("budget must be a non-negative integer")
    if budget == 0 or not text: return ""
    ids=enc.encode(text)
    if len(ids) <= budget: return text
    candidates=[i for i in _character_boundary_token_indices(text,ids,enc) if i <= budget]
    while candidates:
        end=max(candidates)
        raw=b"".join(enc.decode_single_token_bytes(tok) for tok in ids[:end])
        result=raw.decode("utf-8",errors="strict")
        if len(enc.encode(result)) <= budget: return result
        candidates.remove(end)
    return ""

def truncate_to_budget(text: str,budget: int,encoding: str="o200k_base") -> str:
    from .core import get_encoding
    return truncate_with_encoder(text,budget,get_encoding(encoding))
