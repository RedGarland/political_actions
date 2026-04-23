from political_actions.scoring import ScoreComponents, compute_impact_score


def test_compute_impact_score_applies_base_and_action_weights() -> None:
    components = ScoreComponents(
        actor_influence=5.0,
        policy_scope=4.0,
        novelty=3.0,
        downstream_impact=5.0,
        event_type="policy_action",
    )
    assert compute_impact_score(components) == 4.87


def test_compute_impact_score_caps_statements() -> None:
    components = ScoreComponents(
        actor_influence=5.0,
        policy_scope=5.0,
        novelty=5.0,
        downstream_impact=5.0,
        event_type="statement",
    )
    assert compute_impact_score(components) == 3.25


def test_actions_outrank_signals_and_statements() -> None:
    policy_action = ScoreComponents(
        actor_influence=4.0,
        policy_scope=4.4,
        novelty=3.2,
        downstream_impact=4.6,
        event_type="policy_action",
    )
    regulatory_action = ScoreComponents(
        actor_influence=4.0,
        policy_scope=3.8,
        novelty=3.4,
        downstream_impact=4.1,
        event_type="regulatory_action",
    )
    political_signal = ScoreComponents(
        actor_influence=4.5,
        policy_scope=4.0,
        novelty=3.5,
        downstream_impact=4.3,
        event_type="political_signal",
    )
    statement = ScoreComponents(
        actor_influence=4.0,
        policy_scope=3.7,
        novelty=2.9,
        downstream_impact=4.2,
        event_type="statement",
    )

    assert compute_impact_score(policy_action) > compute_impact_score(political_signal)
    assert compute_impact_score(regulatory_action) > compute_impact_score(political_signal)
    assert compute_impact_score(policy_action) > compute_impact_score(statement)
    assert compute_impact_score(regulatory_action) > compute_impact_score(statement)


def test_impact_score_is_capped_at_five() -> None:
    # Extremely strong policy action should cap at 5.0
    components = ScoreComponents(
        actor_influence=5.0,
        policy_scope=5.0,
        novelty=5.0,
        downstream_impact=5.0,
        event_type="policy_action",
    )
    assert compute_impact_score(components) == 5.0
