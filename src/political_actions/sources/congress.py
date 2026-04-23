from __future__ import annotations

from political_actions.schema import SeedEvent


class CongressSource:
    def fetch(self, run_date: str) -> list[SeedEvent]:
        return []
