from __future__ import annotations

from fastapi.testclient import TestClient

from app.agents.orchestrator import run_ic_pipeline
from app.main import app
from evals.run_evals import run_eval_suite


def test_ten_case_ic_eval_suite_passes():
    summary = run_eval_suite()
    assert summary["total"] == 10
    assert summary["passed"] == 10
    assert summary["pass_rate_pct"] == 100.0


def test_four_agent_pipeline_structure_and_markdown():
    memo = run_ic_pipeline("CAT")
    assert len(memo["pipeline_steps"]) == 4
    assert memo["critic"]["status"] == "PASS"
    assert "# Investment Committee Memo: Caterpillar Inc. (CAT)" in memo["markdown_export"]


def test_api_universe_and_single_memo():
    client = TestClient(app)
    assert client.get("/api/health").status_code == 200
    r = client.get("/api/universe")
    assert r.status_code == 200
    assert r.json()["issuer_count"] == 6
    assert r.headers.get("X-Data-Retention") == "zero"

    r_lin = client.get("/api/memos/LIN")
    assert r_lin.status_code == 200
    assert r_lin.json()["comps"]["ev_ebitda"] == 16.8


def test_custom_synthesis_requires_access_code():
    client = TestClient(app)
    r = client.post(
        "/api/synthesize",
        json={"ticker": "CAT", "lens": "Focus on downside covenant risk", "access_code": "WRONG"},
    )
    assert r.status_code == 403
