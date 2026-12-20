from __future__ import annotations

import hmac
from typing import Any, Dict

from openai import OpenAI

from app.config import settings


def verify_access_code(submitted: str) -> bool:
    expected = settings.brief_access_code.strip()
    if not expected:
        return True
    return hmac.compare_digest(submitted.strip(), expected)


def synthesize_custom_lens(memo: Dict[str, Any], lens: str) -> Dict[str, Any]:
    if not settings.openai_api_key:
        return {
            "source": "deterministic",
            "note": (
                f"IC Lens Assessment ({memo['name']}): Focus \"{lens}\". "
                f"EV/EBITDA stands at {memo['comps']['ev_ebitda']}x with {memo['comps']['net_debt_ebitda']}x Net Debt/EBITDA. "
                f"Key IC red-team focus: {memo['redteam']}"
            ),
        }

    prompt = (
        "You are Agent 3 (IC Thesis Synthesizer). Answer the Investment Committee lens below strictly using "
        "the pre-verified numbers and citations provided. No em-dashes. Under 130 words.\n\n"
        f"Issuer: {memo['name']} ({memo['ticker']}) | Stance: {memo['recommendation']}\n"
        f"Comps: EV/EBITDA {memo['comps']['ev_ebitda']}x, FCF Yield {memo['comps']['fcf_yield_pct']}%, "
        f"ROIC {memo['comps']['roic_pct']}%, Net Debt/EBITDA {memo['comps']['net_debt_ebitda']}x\n"
        f"Summary: {memo['summary']}\n"
        f"Red-Team: {memo['redteam']}\n"
        f"IC Lens Question: {lens}"
    )
    try:
        client = OpenAI(api_key=settings.openai_api_key)
        resp = client.chat.completions.create(
            model=settings.openai_model,
            messages=[
                {"role": "system", "content": "Concise citation-grounded Investment Committee analyst."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.2,
            max_tokens=260,
        )
        text = (resp.choices[0].message.content or "").strip()
        if text:
            return {"source": "live", "note": text}
    except Exception:
        pass

    return {
        "source": "deterministic",
        "note": f"IC Lens Assessment ({memo['name']}): {memo['summary']} Red-Team: {memo['redteam']}",
    }
