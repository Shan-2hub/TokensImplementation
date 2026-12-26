# Topic 1 — Implement Tokens in Code

Complete Python assessment implementation for real local token counting with three tiktoken encodings, cost estimation, UTF-8-safe truncation, 50,000-word overlapping chunking, and token-versus-character measurement for English, Python code and Tamil.

## Project source

Download **[Topic1_Implement_Tokens_Final.zip](./Topic1_Implement_Tokens_Final.zip)**. It contains the complete source folder, pinned requirements, tests, scripts, traces, local run summary, and final PDF report.

## Submitted Windows validation (26 Dec 2026)

- Dependency installation: successful (tiktoken==0.12.0, matplotlib==3.10.8, pytest==9.0.2).
- Local counts for the sample prompt: o200k_base=8, cl100k_base=8, p50k_base=9.
- gpt-4o-mini reference estimate: 8 input tokens + 200 expected output tokens = USD 0.0001212.
- Safe truncation result: 100 tokens.
- 50,000 words: 105 chunks, maximum 800 tokens, 80-token overlap.
- Chart generated: reports/tokens_vs_characters.png.
- Guardrails: step cap, timeout, exponential retry, budget rejection, output validation/quarantine, secret scan.
- Tests: **16 passed in 1.22 seconds**.
- Optional live API usage comparison: not run; requires OPENAI_API_KEY in the environment.

The terminal evidence is transcribed into Topic1_Implement_Tokens/reports/local_run_summary.json and traces/.

## Run locally (Windows PowerShell)

    Expand-Archive .\Topic1_Implement_Tokens_Final.zip -DestinationPath .
    cd .\Topic1_Implement_Tokens
    python -m venv .venv
    .\.venv\Scripts\Activate.ps1
    python -m pip install -r requirements.txt
    python scripts/run_all.py
    python scripts/guardrail_evidence.py
    python scripts/secret_scan.py
    python -m pytest -q

## Deployment

The repository's render.yaml defines a free Python web service. It unpacks the source archive, installs the pinned dependencies, runs tests and evidence scripts, and starts the read-only dashboard. Routes:

- / — project dashboard
- /healthz — health check
- /api/results — structured validation summary
- /reports/tokens_vs_characters.png — generated chart (available after the build runner executes)

## Implementation boundaries

The local token counts use the actual tiktoken package. The optional API usage comparison was not executed, so no provider usage fields are claimed. Cost is estimated from the assessment starter price table and is not a live quote. The dashboard displays committed and deployment-generated evidence; it does not make paid API calls or accept arbitrary user prompts.

## Reflection

This implementation treats tokens as the resource that determines context size and model cost. It uses real encoders rather than character heuristics, separates input and output pricing, and truncates on token boundaries while preserving valid UTF-8. The chunker creates overlaps to retain context across boundaries and verifies that every generated chunk stays under its cap. The measurement report compares English, source code and Tamil because character counts alone are unreliable proxies for model tokenization. Reliability controls make the utilities safer to integrate: bounded step counts, request timeouts, capped exponential retries, token-budget rejection, strict response validation, privacy-preserving quarantine, and secret scanning. Local runs do not require an API key. The live comparison remains optional and must be run with an authorized key stored only in the environment. The current price table is the assessment's reference data and should be reviewed before using the estimate for billing decisions.
