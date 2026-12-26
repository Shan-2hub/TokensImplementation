# Topic 1 — Implement Tokens in Code

A runnable Python assessment project covering local token counts with three real tiktoken encodings, model cost estimation, safe truncation, overlapping token chunks for 50,000 words, and a token-versus-character report for English, Python code, and Tamil.

## Repository contents

- `token_lab/`: token counting, cost estimation, UTF-8-safe truncation, bounded chunking, chart generation, guardrails, and optional OpenAI API usage comparison.
- `scripts/`: end-to-end assessment runner, timeout/retry/budget/quarantine evidence, secret scan, and optional API comparison.
- `tests/`: positive, negative, guardrail, UTF-8, chunking, and real tiktoken checks.
- `traces/` and `reports/`: submitted execution summary and generated evidence.
- `web_dashboard.py`: read-only results dashboard and JSON health/evidence endpoints.
- `render.yaml`: Render Free web service blueprint.

## Submitted local Windows validation

The run output provided with the submission (Python 3.11, 26 Dec 2026) confirms:

| Measurement | Result |
|---|---:|
| o200k_base sample tokens | 8 |
| cl100k_base sample tokens | 8 |
| p50k_base sample tokens | 9 |
| gpt-4o-mini estimate (8 input + 200 expected output) | USD 0.0001212 |
| UTF-8-safe truncation budget | 100 tokens |
| Source length | 50,000 words |
| Overlapping chunks | 105 |
| Maximum chunk size | 800 tokens |
| Overlap target | 80 tokens |
| Test suite | **16 passed in 1.22s** |

The report chart was generated at `reports/tokens_vs_characters.png`. The optional live API comparison was not run; it requires an authorized `OPENAI_API_KEY` environment variable.

Guardrail evidence covers the 3-step hard stop, 50 ms timeout, capped exponential retry (0.25s, 0.5s), token-budget rejection at 101/100, malformed response quarantine without persisting raw content, and a clean hard-coded-secret scan.

## Setup and run (Windows PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python scripts/run_all.py
python scripts/guardrail_evidence.py
python scripts/secret_scan.py
python -m pytest -q
```

The required benchmark is fixed at exactly 50,000 words; the runner rejects a different word count. It writes structured summaries and traces under `reports/` and `traces/`.

## Optional real API usage comparison

Set your key in the shell environment (never in source code), then run:

```powershell
$env:OPENAI_API_KEY = "your-key"
python scripts/compare_api_usage.py
Remove-Item Env:OPENAI_API_KEY
```

This makes a real API request and may incur provider charges. It is optional. The default project run makes no paid API calls. Provider usage can differ from a local content-only token count because chat framing and provider-side accounting may add tokens.

## Deployment

The Render blueprint installs the pinned dependencies, runs pytest and all evidence scripts during build, then starts the read-only dashboard.

- `/` — project dashboard
- `/healthz` — service health
- `/api/results` — structured run summary
- `/reports/tokens_vs_characters.png` — generated chart

## Design notes and reflection

Tokens are the practical unit for context limits and model cost, so the implementation counts them before sending a request. It uses the actual tiktoken package rather than character-based approximations and compares three supported encodings. The cost estimator keeps input and expected-output prices separate and validates non-negative integer counts and supported model names. Pricing values are the assessment's reference table, not a live price feed.

Safe truncation works with token IDs and decoded UTF-8 byte boundaries; it does not return partial multibyte characters. The chunker creates overlapping pieces from a 50,000-word input, validates each returned substring against the token cap, and applies a maximum chunk count to prevent unbounded loops. The visual comparison uses English prose, Python code, and Tamil to show why character count alone is not a reliable measure: punctuation, identifiers, vocabulary coverage, and byte patterns affect tokenization.

Reliability controls are implemented as code. They include per-request timeouts, limited exponential retries for transient failures, hard step and token limits, strict validation of API usage responses, quarantine records that contain a digest and reason rather than raw model output, and a secret scan for common key patterns. API credentials are read only from environment variables. The submitted Windows run generated the 50k-word chart and passed all 16 tests. The live API comparison was deliberately not run for the evidence bundle; it can be triggered separately using an authorized environment key. A production deployment should use current provider pricing, secret management, rate limiting, and controlled monitoring.

## Scope and limitations

The optional API comparison is not part of the default build. The dashboard presents run evidence and does not provide an authenticated arbitrary-prompt interface. Estimated USD cost depends on the configured reference price table and is not a billing guarantee.
