# Agentic IC Memo & Thesis Synthesizer

Multi-agent Investment Committee (IC) research orchestrator combining deterministic Python peer comps, citation-grounded filing retrieval, adversarial Bull/Bear red-teaming, and an automated Numerical Grounding Critic across six conflict-free S&P 500 issuers (`CAT`, `DE`, `WMT`, `RTX`, `LIN`, `COST`).

## 4-Agent Architecture

1. **Agent 1 (Deterministic Python Comps & Credit Math):** Computes EV/EBITDA, FCF Yield, ROIC, Net Debt/EBITDA, and peer deltas with zero LLM arithmetic.
2. **Agent 2 (Citation-Grounded Retriever):** Loads verified 10-K/10-Q and earnings-call evidence spans with exact bracketed tags.
3. **Agent 3 (Bull / Bear / Adversarial Red-Team Synthesizer):** Generates Executive Summary, Bull/Bear cases, and a dedicated IC Red-Team pushback scenario.
4. **Agent 4 (Numerical Grounding Critic):** Verifies every bracketed citation against retrieved sources and gates memo output on 100% grounding.

## Quick Start

```bash
uv venv .venv
source .venv/bin/activate
uv pip install -r requirements.txt
cp .env.example .env
python backend/scripts/generate_snapshots.py
python backend/evals/run_evals.py
pytest -q
uvicorn app.main:app --app-dir backend --reload --port 8000
```
