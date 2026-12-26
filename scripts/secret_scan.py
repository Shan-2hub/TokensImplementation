from __future__ import annotations
import re,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
PATTERNS=[re.compile(r"sk-[A-Za-z0-9]{20,}"),re.compile(r"OPENAI_API_KEY\s*=\s*['\"][^'\"]+['\"]")]
def main():
    findings=[]
    for path in ROOT.rglob("*.py"):
        if any(x in {".venv","venv","__pycache__"} for x in path.parts): continue
        text=path.read_text(encoding="utf-8")
        if any(p.search(text) for p in PATTERNS): findings.append(str(path.relative_to(ROOT)))
    if findings: print("SECRET_SCAN: possible hard-coded credentials:",findings); return 1
    print("SECRET_SCAN: no hard-coded API keys detected"); return 0
if __name__=="__main__": raise SystemExit(main())
