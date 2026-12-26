from __future__ import annotations
from pathlib import Path
from typing import Any

SAMPLES = {
    "English prose": "Tokenization turns text into units that language models process. Count before sending requests.",
    "Python code": "def count_tokens(text: str) -> int:\n    return len(encoder.encode(text))\n",
    "Tamil script": "மொழி மாதிரிகளுக்கு உரையை அனுப்பும் முன் டோக்கன்களை எண்ணுங்கள்.",
}

def build_comparison(encoding: Any) -> list[dict[str, int | str]]:
    return [{"category": label, "characters": len(text), "tokens": len(encoding.encode(text)),
             "utf8_bytes": len(text.encode("utf-8"))} for label, text in SAMPLES.items()]

def create_comparison_chart(rows: list[dict[str, int | str]], output_path: str | Path) -> Path:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np
    output_path=Path(output_path); output_path.parent.mkdir(parents=True,exist_ok=True)
    labels=[str(r["category"]) for r in rows]; chars=[int(r["characters"]) for r in rows]
    tokens=[int(r["tokens"]) for r in rows]; x=np.arange(len(labels)); w=.36
    fig,ax=plt.subplots(figsize=(9,5.2))
    ax.bar(x-w/2,chars,w,label="Characters"); ax.bar(x+w/2,tokens,w,label="Tokens")
    ax.set_ylabel("Count"); ax.set_title("Characters vs. tokens by text type (o200k_base)")
    ax.set_xticks(x,labels); ax.legend(); ax.grid(axis="y",alpha=.22); fig.tight_layout()
    fig.savefig(output_path,dpi=180); plt.close(fig); return output_path
