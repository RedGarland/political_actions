# AGENTS.md

## Project
Political Actions Project

## Goal
Build a daily U.S. political actions pipeline:
ingestion -> normalization -> scoring -> ranking -> output

## Stack
- Python
- SQLite for MVP
- SQLAlchemy
- pytest

## Rules
- Prefer simple, modular code
- Keep functions small and testable
- Do not add unnecessary frameworks
- Preserve manual-first MVP design unless asked otherwise
- Prefer deterministic heuristics before AI summarization
- Add or update tests for non-trivial logic changes
- Keep Windows compatibility in commands and paths

## Commands
- Run app:
  python -m political_actions.main --date 2026-04-22 --input data/events_2026_04_22.json

- Run tests:
  pytest -q

## Current priorities
1. White House ingestion
2. Congress ingestion
3. Deduplication
4. Better scoring heuristics
5. Output quality

### /fix-scoring
Improve scoring so policy and regulatory actions outrank statements and political signals.
Preserve base scoring, apply event-type weighting, execution weighting, a statement cap, and a small boost for real actions.
Run the pipeline and show the diff before finalizing.