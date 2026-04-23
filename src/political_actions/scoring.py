from __future__ import annotations

from dataclasses import dataclass


EVENT_TYPE_WEIGHTS = {
    "policy_action": 1.05,
    "regulatory_action": 1.04,
    "political_signal": 0.96,
    "statement": 0.88,
}

EXECUTION_WEIGHTS = {
    "policy_action": 1.04,
    "regulatory_action": 1.03,
    "political_signal": 0.98,
    "statement": 0.92,
}

ACTION_BOOSTS = {
    "policy_action": 0.12,
    "regulatory_action": 0.10,
}

MAX_IMPACT_SCORE = 5.0
STATEMENT_SCORE_CAP = 3.25


@dataclass(frozen=True)
class ScoreComponents:
    actor_influence: float
    policy_scope: float
    novelty: float
    downstream_impact: float
    event_type: str


@dataclass(frozen=True)
class ScoreResult:
    base_score: float
    event_type_weight: float
    execution_weight: float
    action_boost: float
    statement_cap: float | None
    impact_score: float


def compute_base_score(c: ScoreComponents) -> float:
    return (
        c.actor_influence * 0.35
        + c.policy_scope * 0.25
        + c.novelty * 0.20
        + c.downstream_impact * 0.20
    )


def compute_score_result(c: ScoreComponents) -> ScoreResult:
    base_score = compute_base_score(c)
    event_type_weight = EVENT_TYPE_WEIGHTS.get(c.event_type, 1.0)
    execution_weight = EXECUTION_WEIGHTS.get(c.event_type, 1.0)
    action_boost = ACTION_BOOSTS.get(c.event_type, 0.0)

    score = base_score * event_type_weight * execution_weight + action_boost
    score = min(score, MAX_IMPACT_SCORE)
    statement_cap: float | None = None
    if c.event_type == "statement":
        statement_cap = STATEMENT_SCORE_CAP
        score = min(score, statement_cap)

    return ScoreResult(
        base_score=round(base_score, 3),
        event_type_weight=event_type_weight,
        execution_weight=execution_weight,
        action_boost=action_boost,
        statement_cap=statement_cap,
        impact_score=round(score, 3),
    )


def compute_impact_score(c: ScoreComponents) -> float:
    return compute_score_result(c).impact_score
