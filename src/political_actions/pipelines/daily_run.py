from __future__ import annotations

from pathlib import Path

from political_actions.config import get_settings
from political_actions.db import get_session_factory, init_db
from political_actions.output import render_daily_brief, write_ranked_json
from political_actions.pipelines.manual_seed import load_seed_events, upsert_seed_events, write_scoring_debug
from political_actions.sources.white_house import WhiteHouseSource


def run_daily_seed_pipeline(run_date: str, input_path: str | Path, enable_white_house: bool = True, recompute: bool = False) -> dict[str, str]:
    settings = get_settings()
    init_db()
    SessionFactory = get_session_factory()

    # Load manual seed events
    seed_events = load_seed_events(input_path)

    # Optionally fetch from White House source
    if enable_white_house:
        try:
            wh_source = WhiteHouseSource()
            wh_events = wh_source.fetch(run_date)
            wh_source.close()
            # Merge White House events with manual input
            seed_events = seed_events + wh_events
        except Exception as e:
            print(f"Warning: White House fetch failed: {e}")

    with SessionFactory.begin() as session:
        ranked = upsert_seed_events(
            session,
            seed_events=seed_events,
            scoring_version=settings.scoring_version,
            recompute=recompute,
        )

    text_path = render_daily_brief(run_date=run_date, ranked_events=ranked, outdir=str(settings.project_root / "output"))
    json_path = write_ranked_json(run_date=run_date, ranked_events=ranked, outdir=str(settings.project_root / "output"))
    debug_path = write_scoring_debug(run_date=run_date, ranked_events=ranked, outdir=str(settings.project_root / "output"))

    return {
        "daily_brief": text_path,
        "ranked_json": json_path,
        "scoring_debug": debug_path,
        "database_url": settings.database_url,
    }
