# Political Actions Project Starter

A local MVP for ranking daily U.S. political actions by impact.

## What this does

- Initializes a SQLite database
- Loads a seed JSON file of political events
- Normalizes and stores events
- Assigns first-pass feature scores
- Computes an impact score
- Ranks events
- Writes text and JSON outputs

## Quick start

```bash
python -m venv .venv
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
set PYTHONPATH=src
python -m political_actions.main --date 2026-04-22 --input data/events_2026_04_22.json
```

PowerShell alternative:

```powershell
$env:PYTHONPATH = "src"
python -m political_actions.main --date 2026-04-22 --input data/events_2026_04_22.json
```

## Output

The run writes:

- `output/2026-04-22_daily_brief.txt`
- `output/2026-04-22_ranked_events.json`
- `data/political_actions.db`

## Notes

This starter keeps scoring transparent and editable. The goal is to test product usefulness first, then automate more sources.
