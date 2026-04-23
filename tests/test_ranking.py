from political_actions.ranking import rank_events


def test_rank_events_orders_descending() -> None:
    ranked = rank_events(
        [
            {"title": "B", "impact_score": 2.0},
            {"title": "A", "impact_score": 4.0},
            {"title": "C", "impact_score": 3.0},
        ]
    )
    assert [item["title"] for item in ranked] == ["A", "C", "B"]
    assert [item["rank_position"] for item in ranked] == [1, 2, 3]
