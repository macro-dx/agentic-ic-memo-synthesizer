from __future__ import annotations

import sys
from pathlib import Path
from typing import Any, Dict, List

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.agents.issuer_data import ISSUER_DATA  # noqa: E402
from app.agents.orchestrator import run_ic_pipeline  # noqa: E402


def run_eval_suite() -> Dict[str, Any]:
    results: List[Dict[str, Any]] = []
    for item in ISSUER_DATA:
        sym = item["ticker"]
        memo = run_ic_pipeline(sym)
        c = memo["critic"]
        results.append(
            {
                "id": f"IC-GROUND-{sym}",
                "ticker": sym,
                "check": "critic_zero_ungrounded",
                "passed": c["status"] == "PASS" and c["ungrounded_citations"] == 0,
                "detail": f"{c['verified_citations']} citations verified, 0 ungrounded",
            }
        )

    # 4 deterministic math checks
    for sym, expected_ev in [("CAT", 14.2), ("DE", 13.6), ("LIN", 16.8), ("COST", 32.7)]:
        memo = run_ic_pipeline(sym)
        actual = memo["comps"]["ev_ebitda"]
        results.append(
            {
                "id": f"IC-MATH-{sym}",
                "ticker": sym,
                "check": "ev_ebitda_exact",
                "passed": abs(actual - expected_ev) < 0.05,
                "detail": f"EV/EBITDA={actual:.1f}x vs {expected_ev:.1f}x",
            }
        )

    passed = sum(1 for r in results if r["passed"])
    return {
        "total": len(results),
        "passed": passed,
        "pass_rate_pct": round((passed / max(len(results), 1)) * 100.0, 1),
        "results": results,
    }


if __name__ == "__main__":
    summary = run_eval_suite()
    print(f"IC Memo Evals: {summary['passed']}/{summary['total']} passed ({summary['pass_rate_pct']}%)")
    if summary["passed"] != summary["total"]:
        sys.exit(1)
