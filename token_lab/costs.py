from __future__ import annotations
from .core import get_encoding

# USD per 1M tokens; assessment reference table, not a live pricing feed.
PRICE_TABLE_USD_PER_MILLION = {"gpt-4o-mini": (0.15, 0.60)}

def _non_negative_int(value: int, field: str) -> None:
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ValueError(f"{field} must be a non-negative integer")

def estimate_cost(model: str, input_tokens: int, output_tokens: int) -> float:
    _non_negative_int(input_tokens, "input_tokens")
    _non_negative_int(output_tokens, "output_tokens")
    if model not in PRICE_TABLE_USD_PER_MILLION:
        raise ValueError(f"Unknown model {model!r}")
    pin, pout = PRICE_TABLE_USD_PER_MILLION[model]
    return (input_tokens * pin + output_tokens * pout) / 1_000_000

def estimate_prompt_cost(model: str, prompt: str, expected_output_tokens: int,
                         encoding: str = "o200k_base") -> dict:
    if not isinstance(prompt, str):
        raise TypeError("prompt must be a string")
    _non_negative_int(expected_output_tokens, "expected_output_tokens")
    tokens = len(get_encoding(encoding).encode(prompt))
    return {"model": model, "input_tokens": tokens, "expected_output_tokens": expected_output_tokens,
            "estimated_cost_usd": estimate_cost(model, tokens, expected_output_tokens), "encoding": encoding}
