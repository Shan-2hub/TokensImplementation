from __future__ import annotations
from functools import lru_cache
from typing import Any

SUPPORTED_ENCODINGS = ("o200k_base", "cl100k_base", "p50k_base")

@lru_cache(maxsize=len(SUPPORTED_ENCODINGS))
def get_encoding(name: str) -> Any:
    if name not in SUPPORTED_ENCODINGS:
        raise ValueError(f"Unsupported encoding {name!r}")
    try:
        import tiktoken
    except ImportError as exc:
        raise RuntimeError("Install project requirements to use tiktoken") from exc
    return tiktoken.get_encoding(name)

def _validate_text(text: str) -> None:
    if not isinstance(text, str):
        raise TypeError("text must be a string")

def count_tokens(text: str, encoding: str = "o200k_base") -> int:
    _validate_text(text)
    return len(get_encoding(encoding).encode(text))

def count_all_encodings(text: str) -> dict[str, int]:
    _validate_text(text)
    return {name: len(get_encoding(name).encode(text)) for name in SUPPORTED_ENCODINGS}

def count_with_encoder(text: str, enc: Any) -> int:
    _validate_text(text)
    return len(enc.encode(text))
