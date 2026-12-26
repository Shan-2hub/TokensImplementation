from __future__ import annotations
import argparse,json,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT))
from token_lab.core import SUPPORTED_ENCODINGS,get_encoding
from token_lab.costs import estimate_prompt_cost
from token_lab.chunking import chunk_with_encoder
from token_lab.reporting import build_comparison,create_comparison_chart
from token_lab.truncation import truncate_with_encoder

def write_json(path,data):
    path.parent.mkdir(parents=True,exist_ok=True); path.write_text(json.dumps(data,indent=2,ensure_ascii=False),encoding="utf-8")

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--word-count",type=int,default=50000)
    parser.add_argument("--chunk-size",type=int,default=800)
    parser.add_argument("--overlap",type=int,default=80)
    args=parser.parse_args()
    if args.word_count!=50000: parser.error("required benchmark uses exactly 50,000 words")
    started=time.perf_counter(); reports=ROOT/"reports"; traces=ROOT/"traces"; reports.mkdir(exist_ok=True)
    enc=get_encoding("o200k_base"); sample="Agents budget tokens before they spend them."
    counts={name:len(get_encoding(name).encode(sample)) for name in SUPPORTED_ENCODINGS}
    estimate=estimate_prompt_cost("gpt-4o-mini",sample,200)
    long_doc="This is a long multilingual token accounting document. "*250
    truncated=truncate_with_encoder(long_doc,100,enc)
    if len(enc.encode(truncated))>100: raise AssertionError("truncation exceeded budget")
    text=" ".join("enterprise" if i%2==0 else "tokenization" for i in range(50000))
    chunks=chunk_with_encoder(text,args.chunk_size,args.overlap,enc,max_chunks=10000)
    chunk_counts=[c.token_count for c in chunks]
    if len(text.split())!=50000 or not chunks or max(chunk_counts)>args.chunk_size: raise AssertionError("chunk benchmark failed")
    rows=build_comparison(enc); create_comparison_chart(rows,reports/"tokens_vs_characters.png")
    summary={"status":"completed","encoding_counts":counts,"cost_estimate":estimate,
        "truncation_tokens":len(enc.encode(truncated)),"source_words":50000,
        "chunk_count":len(chunks),"maximum_chunk_tokens":max(chunk_counts),
        "overlap_tokens":args.overlap,"chart":"reports/tokens_vs_characters.png",
        "runtime_seconds":round(time.perf_counter()-started,4),
        "live_api_comparison":"not run; optional script requires OPENAI_API_KEY"}
    write_json(reports/"local_run_summary.json",summary)
    write_json(reports/"comparison_data.json",{"encoding":"o200k_base","rows":rows})
    write_json(traces/"encoding_comparison.json",{"counts":counts,"sample":sample})
    write_json(traces/"chunking_50k_words.json",{"word_count":50000,"chunk_count":len(chunks),
        "chunk_cap":args.chunk_size,"maximum_chunk_tokens":max(chunk_counts),"overlap":args.overlap})
    write_json(traces/"cost_estimate.json",estimate)
    print(json.dumps(summary,indent=2,ensure_ascii=False))
    return 0
if __name__=="__main__": raise SystemExit(main())
