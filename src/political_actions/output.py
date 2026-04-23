from __future__ import annotations

from pathlib import Path
import json



def render_daily_brief(run_date: str, ranked_events: list[dict], outdir: str = "output") -> str:
    lines: list[str] = [f"Top 10 Political Actions — {run_date}", ""]
    for item in ranked_events[:10]:
        lines.extend(
            [
                f"{item['rank_position']}. {item['title']}",
                f"Actor: {item['actor_name']}",
                f"Type: {item['event_type']}",
                f"Impact Score: {item['impact_score']}",
                "",
                "What happened:",
                item.get("summary") or "",
                "",
                "Why it matters:",
                item.get("why_it_matters") or "TBD",
                "",
                "Most underreported signal:",
                item.get("underreported_signal") or "TBD",
                "",
                "Emerging pattern:",
                item.get("emerging_pattern") or "TBD",
                "",
                f"Source: {item.get('source_url') or ''}",
                "",
                "-" * 72,
                "",
            ]
        )

    out_path = Path(outdir)
    out_path.mkdir(parents=True, exist_ok=True)
    outfile = out_path / f"{run_date}_daily_brief.txt"
    outfile.write_text("\n".join(lines), encoding="utf-8")
    return str(outfile)



def write_ranked_json(run_date: str, ranked_events: list[dict], outdir: str = "output") -> str:
    out_path = Path(outdir)
    out_path.mkdir(parents=True, exist_ok=True)
    outfile = out_path / f"{run_date}_ranked_events.json"
    outfile.write_text(json.dumps(ranked_events, indent=2, ensure_ascii=False), encoding="utf-8")
    return str(outfile)
