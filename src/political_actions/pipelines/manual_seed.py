from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from political_actions.config import get_settings
from political_actions.db import get_or_create_actor
from political_actions.models import Event, EventFeature, EventScore
from political_actions.ranking import rank_events
from political_actions.schema import SeedEvent
from political_actions.scoring import ScoreComponents, compute_score_result



def load_seed_events(input_path: str | Path) -> list[SeedEvent]:
    data = json.loads(Path(input_path).read_text(encoding="utf-8"))
    return [SeedEvent.model_validate(item) for item in data]



def write_scoring_debug(run_date: str, ranked_events: list[dict], outdir: str | Path) -> str:
    """Write scoring debug JSON with full component breakdown."""
    debug_data = {
        "run_date": run_date,
        "events": [
            {
                "event_id": e["event_id"],
                "title": e["title"],
                "actor_name": e["actor_name"],
                "actor_type": e["actor_type"],
                "scoring": {
                    "actor_influence": e["actor_influence"],
                    "policy_scope": e["policy_scope"],
                    "novelty": e["novelty"],
                    "downstream_impact": e["downstream_impact"],
                    "base_score": e["base_score"],
                    "event_type_weight": e["event_type_weight"],
                    "execution_weight": e["execution_weight"],
                    "action_boost": e["action_boost"],
                    "statement_cap": e["statement_cap"],
                    "impact_score": e["impact_score"],
                },
                "rank_position": e.get("rank_position"),
            }
            for e in ranked_events
        ],
    }
    outpath = Path(outdir) / f"{run_date}_scoring_debug.json"
    outpath.write_text(json.dumps(debug_data, indent=2), encoding="utf-8")
    return str(outpath)



def upsert_seed_events(session: Session, seed_events: list[SeedEvent], scoring_version: str, recompute: bool = False) -> list[dict]:
    now_iso = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    ranked_material: list[dict] = []

    for seed in seed_events:
        actor = get_or_create_actor(session, actor_name=seed.actor_name, actor_type=seed.actor_type)

        existing = session.execute(
            select(Event).where(
                Event.source_system == seed.source_system,
                Event.source_event_id == seed.source_event_id,
            )
        ).scalar_one_or_none()

        if existing is not None and not recompute:
            # Skip duplicates when not recomputing
            continue

        if existing is None:
            # Create new event
            event = Event(
                source_system=seed.source_system,
                source_event_id=seed.source_event_id,
                actor_id=actor.actor_id,
                event_date=seed.event_date,
                event_ts=seed.event_ts,
                title=seed.title,
                summary=seed.summary,
                source_url=str(seed.source_url),
                raw_text=seed.raw_text,
                event_type=seed.event_type,
                jurisdiction=seed.jurisdiction,
                status="new",
                created_at=now_iso,
            )
            session.add(event)
            session.flush()

            # Insert features for new event
            features = EventFeature(
                event_id=event.event_id,
                policy_scope=seed.policy_scope,
                novelty=seed.novelty,
                downstream_impact=seed.downstream_impact,
                media_visibility=seed.media_visibility,
                confidence=seed.confidence,
                notes=seed.notes,
                why_it_matters=seed.why_it_matters,
                underreported_signal=seed.underreported_signal,
                emerging_pattern=seed.emerging_pattern,
            )
            session.add(features)

            components = ScoreComponents(
                actor_influence=actor.influence_base,
                policy_scope=seed.policy_scope,
                novelty=seed.novelty,
                downstream_impact=seed.downstream_impact,
                event_type=seed.event_type,
            )
            score_result = compute_score_result(components)
            impact_score = score_result.impact_score

            score = EventScore(
                event_id=event.event_id,
                actor_influence=actor.influence_base,
                impact_score=impact_score,
                rank_position=None,
                scoring_version=scoring_version,
                scored_at=now_iso,
            )
            session.add(score)

            ranked_material.append(
                {
                    "event_id": event.event_id,
                    "title": event.title,
                    "actor_name": actor.actor_name,
                    "actor_type": actor.actor_type,
                    "event_type": event.event_type,
                    "summary": event.summary,
                    "source_url": event.source_url,
                    "policy_scope": seed.policy_scope,
                    "novelty": seed.novelty,
                    "downstream_impact": seed.downstream_impact,
                    "actor_influence": actor.influence_base,
                    "base_score": score_result.base_score,
                    "event_type_weight": score_result.event_type_weight,
                    "execution_weight": score_result.execution_weight,
                    "action_boost": score_result.action_boost,
                    "statement_cap": score_result.statement_cap,
                    "impact_score": impact_score,
                    "why_it_matters": seed.why_it_matters,
                    "underreported_signal": seed.underreported_signal,
                    "emerging_pattern": seed.emerging_pattern,
                }
            )
        else:
            # Recompute for existing event
            event = existing

            # Update or create features
            latest_feat = session.execute(
                select(EventFeature)
                .where(EventFeature.event_id == event.event_id)
                .order_by(EventFeature.feature_id.desc())
            ).scalars().first()

            if latest_feat is None:
                latest_feat = EventFeature(
                    event_id=event.event_id,
                    policy_scope=seed.policy_scope,
                    novelty=seed.novelty,
                    downstream_impact=seed.downstream_impact,
                    media_visibility=seed.media_visibility,
                    confidence=seed.confidence,
                    notes=seed.notes,
                    why_it_matters=seed.why_it_matters,
                    underreported_signal=seed.underreported_signal,
                    emerging_pattern=seed.emerging_pattern,
                )
                session.add(latest_feat)
            else:
                latest_feat.policy_scope = seed.policy_scope
                latest_feat.novelty = seed.novelty
                latest_feat.downstream_impact = seed.downstream_impact
                latest_feat.media_visibility = seed.media_visibility
                latest_feat.confidence = seed.confidence
                latest_feat.notes = seed.notes
                latest_feat.why_it_matters = seed.why_it_matters
                latest_feat.underreported_signal = seed.underreported_signal
                latest_feat.emerging_pattern = seed.emerging_pattern

            # Use the stored event_type for computation (seed should match)
            components = ScoreComponents(
                actor_influence=actor.influence_base,
                policy_scope=seed.policy_scope,
                novelty=seed.novelty,
                downstream_impact=seed.downstream_impact,
                event_type=event.event_type,
            )
            score_result = compute_score_result(components)
            impact_score = score_result.impact_score

            # Insert a new EventScore record for recompute
            score = EventScore(
                event_id=event.event_id,
                actor_influence=actor.influence_base,
                impact_score=impact_score,
                rank_position=None,
                scoring_version=scoring_version,
                scored_at=now_iso,
            )
            session.add(score)

            ranked_material.append(
                {
                    "event_id": event.event_id,
                    "title": event.title,
                    "actor_name": actor.actor_name,
                    "actor_type": actor.actor_type,
                    "event_type": event.event_type,
                    "summary": event.summary,
                    "source_url": event.source_url,
                    "policy_scope": seed.policy_scope,
                    "novelty": seed.novelty,
                    "downstream_impact": seed.downstream_impact,
                    "actor_influence": actor.influence_base,
                    "base_score": score_result.base_score,
                    "event_type_weight": score_result.event_type_weight,
                    "execution_weight": score_result.execution_weight,
                    "action_boost": score_result.action_boost,
                    "statement_cap": score_result.statement_cap,
                    "impact_score": impact_score,
                    "why_it_matters": seed.why_it_matters,
                    "underreported_signal": seed.underreported_signal,
                    "emerging_pattern": seed.emerging_pattern,
                }
            )

        # No-op here; creation and recompute paths above already handled

    session.flush()
    ranked = rank_events(ranked_material)

    for item in ranked:
        # Update the latest score row for this event with the rank
        latest_score = session.execute(
            select(EventScore)
            .where(EventScore.event_id == item["event_id"])
            .order_by(EventScore.score_id.desc())
        ).scalars().first()
        if latest_score is not None:
            latest_score.rank_position = item["rank_position"]

    return ranked
