from __future__ import annotations

import argparse
from pathlib import Path

from political_actions.pipelines.daily_run import run_daily_seed_pipeline



def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run the Political Actions MVP pipeline.")
    parser.add_argument("--date", required=True, help="Run date in YYYY-MM-DD format.")
    parser.add_argument("--input", required=True, help="Path to seed event JSON file.")
    parser.add_argument("--recompute", action="store_true", help="Recompute scores for existing events instead of skipping duplicates.")
    return parser



def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    results = run_daily_seed_pipeline(run_date=args.date, input_path=Path(args.input), recompute=args.recompute)
    print("Run complete")
    print(f"Daily brief: {results['daily_brief']}")
    print(f"Ranked JSON: {results['ranked_json']}")
    print(f"Database: {results['database_url']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
