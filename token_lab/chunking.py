from __future__ import annotations
from dataclasses import dataclass
from typing import Any
from .truncation import _character_boundary_token_indices

MAX_CHUNKS_HARD_LIMIT=50_000
class ChunkLimitExceeded(RuntimeError): pass

@dataclass(frozen=True)
class TokenChunk:
    index:int
    start_token:int
    end_token:int
    token_count:int
    text:str

def chunk_with_encoder(text:str,size:int,overlap:int,enc:Any,max_chunks:int=10_000)->list[TokenChunk]:
    if not isinstance(text,str): raise TypeError("text must be a string")
    if isinstance(size,bool) or not isinstance(size,int) or size<=0: raise ValueError("size must be positive")
    if isinstance(overlap,bool) or not isinstance(overlap,int) or overlap<0 or overlap>=size: raise ValueError("overlap must satisfy 0 <= overlap < size")
    if isinstance(max_chunks,bool) or not isinstance(max_chunks,int) or max_chunks<=0 or max_chunks>MAX_CHUNKS_HARD_LIMIT: raise ValueError("max_chunks is outside permitted limits")
    if not text:return []
    ids=enc.encode(text)
    if not ids:return []
    boundaries=_character_boundary_token_indices(text,ids,enc)
    chunks=[]; start=0
    while start<len(ids):
        if len(chunks)>=max_chunks: raise ChunkLimitExceeded(f"STEP_LIMIT: max_chunks={max_chunks}")
        ends=[i for i in boundaries if start<i<=min(start+size,len(ids))]
        if not ends:
            ends=[i for i in boundaries if i>start]
        if not ends: break
        end=max(ends)
        raw=b"".join(enc.decode_single_token_bytes(tok) for tok in ids[start:end])
        part=raw.decode("utf-8",errors="strict")
        while len(enc.encode(part))>size:
            smaller=[i for i in boundaries if start<i<end]
            if not smaller: raise RuntimeError("Cannot form valid UTF-8 chunk within token cap")
            end=max(smaller); part=b"".join(enc.decode_single_token_bytes(tok) for tok in ids[start:end]).decode("utf-8")
        count=len(enc.encode(part))
        if count>size: raise RuntimeError("chunk exceeds token cap")
        chunks.append(TokenChunk(len(chunks),start,end,count,part))
        if end>=len(ids): break
        target=max(start+1,end-overlap if overlap else end)
        nexts=[i for i in boundaries if target<=i<end]
        start=min(nexts) if nexts else end
    return chunks

def chunk_text(text:str,size:int=800,overlap:int=80,encoding:str="o200k_base",max_chunks:int=10_000)->list[TokenChunk]:
    from .core import get_encoding
    return chunk_with_encoder(text,size,overlap,get_encoding(encoding),max_chunks)
