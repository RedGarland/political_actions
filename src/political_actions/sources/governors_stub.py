from __future__ import annotations

from political_actions.schema import SeedEvent


class GovernorsStubSource:
    def fetch(self, run_date: str) -> list[SeedEvent]:
        return []
