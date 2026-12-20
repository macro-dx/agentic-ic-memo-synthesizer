from __future__ import annotations

from pydantic import BaseModel, Field


class CustomMemoRequest(BaseModel):
    ticker: str = Field(..., min_length=1, max_length=10)
    lens: str = Field(..., min_length=5, max_length=260)
    access_code: str = Field(..., min_length=1, max_length=64)
