from __future__ import annotations


def rank_events(scored_events: list[dict]) -> list[dict]:
    ranked = sorted(scored_events, key=lambda item: item["impact_score"], reverse=True)
    for idx, item in enumerate(ranked, start=1):
        item["rank_position"] = idx
    return ranked
