from __future__ import annotations
import argparse,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT))
from token_lab.api_client import live_chat_completion

def main():
    p=argparse.ArgumentParser(description="Compare local tiktoken counts with real API usage.")
    p.add_argument("--model",default="gpt-4o-mini")
    p.add_argument("--prompt",default="Count tokens locally, then compare with this API request's usage.")
    p.add_argument("--max-output-tokens",type=int,default=80)
    p.add_argument("--timeout",type=float,default=20)
    args=p.parse_args()
    result=live_chat_completion(args.prompt,model=args.model,max_output_tokens=args.max_output_tokens,timeout_seconds=args.timeout)
    result_path=ROOT/"traces"/"api_usage_comparison.json"; result_path.parent.mkdir(exist_ok=True)
    result_path.write_text(json.dumps(result,indent=2),encoding="utf-8")
    print(json.dumps(result,indent=2))
if __name__=="__main__": main()
