from __future__ import annotations

import logging
from datetime import datetime
from typing import Optional

import httpx

from political_actions.schema import SeedEvent

logger = logging.getLogger(__name__)

WHITE_HOUSE_API_BASE = "https://api.whitehouse.gov/v1"


class WhiteHouseSource:
    """Ingestion source for White House announcements and statements."""

    def __init__(self, api_base: str = WHITE_HOUSE_API_BASE, api_key: Optional[str] = None):
        self.api_base = api_base
        self.api_key = api_key
        self._client: Optional[httpx.Client] = None

    @property
    def client(self) -> httpx.Client:
        if self._client is None:
            headers = {"Accept": "application/json"}
            if self.api_key:
                headers["Authorization"] = f"Bearer {self.api_key}"
            self._client = httpx.Client(base_url=self.api_base, headers=headers, timeout=30.0)
        return self._client

    def close(self) -> None:
        if self._client is not None:
            self._client.close()
            self._client = None

    def fetch(self, run_date: str) -> list[SeedEvent]:
        """Fetch White House events for the given date.

        Args:
            run_date: Date in YYYY-MM-DD format.

        Returns:
            List of SeedEvent objects from White House sources.
        """
        try:
            events = self._fetch_presidential_actions(run_date)
            statements = self._fetch_press_statements(run_date)
            return events + statements
        except Exception as e:
            logger.warning(f"White House fetch failed: {e}")
            return []

    def _fetch_presidential_actions(self, run_date: str) -> list[SeedEvent]:
        """Fetch presidential actions (orders, memoranda, etc.)."""
        # White House API structure - adjust based on actual API
        # For now, implement with proper error handling
        try:
            # Placeholder: replace with actual API endpoint when available
            # response = self.client.get("/presidential-actions", params={"date": run_date})
            # return self._parse_presidential_actions(response.json())
            return []
        except httpx.HTTPError as e:
            logger.debug(f"Presidential actions fetch error: {e}")
            return []

    def _fetch_press_statements(self, run_date: str) -> list[SeedEvent]:
        """Fetch press statements and briefings."""
        try:
            # Placeholder: replace with actual API endpoint when available
            return []
        except httpx.HTTPError as e:
            logger.debug(f"Press statements fetch error: {e}")
            return []

    def _parse_presidential_actions(self, data: list[dict]) -> list[SeedEvent]:
        """Parse presidential action data into SeedEvents."""
        events = []
        for item in data:
            try:
                event = SeedEvent(
                    source_system="white_house",
                    source_event_id=f"wh_action_{item.get('id', '')}",
                    actor_name="President of the United States",
                    actor_type="federal_executive",
                    event_date=item.get("date", ""),
                    title=item.get("title", ""),
                    summary=item.get("description", ""),
                    source_url=item.get("url", ""),
                    event_type=item.get("type", "presidential_action"),
                    jurisdiction="federal",
                    policy_scope=item.get("policy_scope", 3.0),
                    novelty=item.get("novelty", 3.0),
                    downstream_impact=item.get("impact", 3.0),
                )
                events.append(event)
            except Exception as e:
                logger.debug(f"Failed to parse presidential action: {e}")
        return events

    def _parse_press_statements(self, data: list[dict]) -> list[SeedEvent]:
        """Parse press statement data into SeedEvents."""
        events = []
        for item in data:
            try:
                event = SeedEvent(
                    source_system="white_house",
                    source_event_id=f"wh_statement_{item.get('id', '')}",
                    actor_name="White House",
                    actor_type="federal_executive",
                    event_date=item.get("date", ""),
                    title=item.get("title", ""),
                    summary=item.get("excerpt", ""),
                    source_url=item.get("url", ""),
                    event_type="press_statement",
                    jurisdiction="federal",
                    policy_scope=item.get("policy_scope", 2.0),
                    novelty=item.get("novelty", 2.0),
                    downstream_impact=item.get("impact", 2.0),
                )
                events.append(event)
            except Exception as e:
                logger.debug(f"Failed to parse press statement: {e}")
        return events
