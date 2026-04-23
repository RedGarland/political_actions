from __future__ import annotations

from typing import Protocol

from political_actions.schema import SeedEvent


class SourceClient(Protocol):
    def fetch(self, run_date: str) -> list[SeedEvent]:
        ...
