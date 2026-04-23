from __future__ import annotations

import os
from datetime import datetime

import pytest
from pydantic import HttpUrl
from sqlalchemy import select

from political_actions.config import get_settings
from political_actions.db import get_session_factory, init_db
from political_actions.models import Event, EventScore
from political_actions.pipelines.manual_seed import upsert_seed_events
from political_actions.schema import SeedEvent


@pytest.fixture()
def temp_db(tmp_path, monkeypatch):
    db_path = tmp_path / "test_recompute.db"
    monkeypatch.setenv("POLITICAL_ACTIONS_DATABASE_URL", f"sqlite:///{db_path.as_posix()}")
    init_db()
    yield


def _make_seed(event_id_suffix: str, event_type: str = "policy_action", policy_scope: float = 4.0,
               novelty: float = 3.0, downstream_impact: float = 4.0) -> SeedEvent:
    return SeedEvent(
        source_system="manual",
        source_event_id=f"evt-recompute-{event_id_suffix}",
        actor_name="Governor of California",
        actor_type="governor",
        event_date="2026-04-23",
        title=f"Recompute test event {event_id_suffix}",
        summary="Test summary",
        source_url=HttpUrl("https://example.com/recompute"),
        event_type=event_type,
        jurisdiction="state",
        policy_scope=policy_scope,
        novelty=novelty,
        downstream_impact=downstream_impact,
        media_visibility=3.0,
        confidence=1.0,
    )


def test_recompute_skips_when_flag_false_and_includes_when_true(temp_db):
    # Initial insert
    SessionFactory = get_session_factory()
    with SessionFactory.begin() as session:
        ranked1 = upsert_seed_events(session, [
            _make_seed("001", policy_scope=4.4, novelty=3.2, downstream_impact=4.6)
        ], scoring_version="test_v1", recompute=False)
        assert len(ranked1) == 1

    # Second run with same seed and recompute=False -> should skip, returning empty ranked material
    with SessionFactory.begin() as session:
        ranked2 = upsert_seed_events(session, [
            _make_seed("001", policy_scope=4.4, novelty=3.2, downstream_impact=4.6)
        ], scoring_version="test_v1", recompute=False)
        assert ranked2 == []

    # Third run with same seed and recompute=True -> should include in ranked output
    with SessionFactory.begin() as session:
        ranked3 = upsert_seed_events(session, [
            _make_seed("001", policy_scope=4.5, novelty=3.3, downstream_impact=4.7)
        ], scoring_version="test_v2", recompute=True)
        assert len(ranked3) == 1
        # rank_position should be assigned
        assert ranked3[0]["rank_position"] == 1

    # Verify latest EventScore was updated with rank_position
    with SessionFactory() as session:
        ev: Event = session.execute(select(Event).where(Event.source_event_id == "evt-recompute-001")).scalar_one()
        latest_score: EventScore = session.execute(
            select(EventScore).where(EventScore.event_id == ev.event_id).order_by(EventScore.score_id.desc())
        ).scalars().first()
        assert latest_score is not None
        assert latest_score.rank_position == 1