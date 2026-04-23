from __future__ import annotations

from pydantic import BaseModel, Field, HttpUrl
from typing import Optional


class SeedEvent(BaseModel):
    source_system: str
    source_event_id: str
    actor_name: str
    actor_type: str
    event_date: str
    event_ts: Optional[str] = None
    title: str
    summary: str
    source_url: HttpUrl
    raw_text: Optional[str] = None
    event_type: str
    jurisdiction: str
    policy_scope: float = Field(ge=0.0, le=5.0)
    novelty: float = Field(ge=0.0, le=5.0)
    downstream_impact: float = Field(ge=0.0, le=5.0)
    media_visibility: float = Field(default=0.0, ge=0.0, le=5.0)
    why_it_matters: Optional[str] = None
    underreported_signal: Optional[str] = None
    emerging_pattern: Optional[str] = None
    confidence: float = Field(default=1.0, ge=0.0, le=1.0)
    notes: Optional[str] = None
