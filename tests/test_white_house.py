"""Tests for White House source ingestion module."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest
from pydantic import HttpUrl

from political_actions.schema import SeedEvent
from political_actions.sources.white_house import WhiteHouseSource


class TestWhiteHouseSource:
    """Test cases for WhiteHouseSource class."""

    def test_init_default_api_base(self) -> None:
        """Test initialization with default API base."""
        source = WhiteHouseSource()
        assert source.api_base == "https://api.whitehouse.gov/v1"
        assert source.api_key is None
        source.close()

    def test_init_custom_api_base(self) -> None:
        """Test initialization with custom API base."""
        source = WhiteHouseSource(api_base="https://custom.api/v1", api_key="test-key")
        assert source.api_base == "https://custom.api/v1"
        assert source.api_key == "test-key"
        source.close()

    def test_fetch_returns_empty_on_error(self) -> None:
        """Test that fetch returns empty list on network error."""
        source = WhiteHouseSource()
        with patch.object(source, "_fetch_presidential_actions", side_effect=Exception("Network error")):
            result = source.fetch("2026-04-22")
        assert result == []

    def test_fetch_combines_presidential_and_statements(self) -> None:
        """Test that fetch combines presidential actions and press statements."""
        source = WhiteHouseSource()
        mock_presidential = [
            SeedEvent(
                source_system="white_house",
                source_event_id="wh_action_1",
                actor_name="President of the United States",
                actor_type="federal_executive",
                event_date="2026-04-22",
                title="Executive Order on Climate",
                summary="New climate policy",
                source_url=HttpUrl("https://whitehouse.gov/orders/1"),
                event_type="presidential_action",
                jurisdiction="federal",
                policy_scope=4.0,
                novelty=3.0,
                downstream_impact=5.0,
            )
        ]
        mock_statements = [
            SeedEvent(
                source_system="white_house",
                source_event_id="wh_statement_1",
                actor_name="White House",
                actor_type="federal_executive",
                event_date="2026-04-22",
                title="Press Briefing",
                summary="Daily briefing summary",
                source_url=HttpUrl("https://whitehouse.gov/briefings/1"),
                event_type="press_statement",
                jurisdiction="federal",
                policy_scope=2.0,
                novelty=2.0,
                downstream_impact=2.0,
            )
        ]
        with patch.object(source, "_fetch_presidential_actions", return_value=mock_presidential):
            with patch.object(source, "_fetch_press_statements", return_value=mock_statements):
                result = source.fetch("2026-04-22")

        assert len(result) == 2
        assert result[0].source_event_id == "wh_action_1"
        assert result[1].source_event_id == "wh_statement_1"

    def test_parse_presidential_actions_empty_data(self) -> None:
        """Test parsing presidential actions with empty data."""
        source = WhiteHouseSource()
        result = source._parse_presidential_actions([])
        assert result == []

    def test_parse_press_statements_empty_data(self) -> None:
        """Test parsing press statements with empty data."""
        source = WhiteHouseSource()
        result = source._parse_press_statements([])
        assert result == []

    def test_client_lazy_initialization(self) -> None:
        """Test that HTTP client is lazily initialized."""
        source = WhiteHouseSource()
        # Client should be None before first access
        assert source._client is None
        # Accessing client property should create it
        _ = source.client
        assert source._client is not None
        source.close()

    def test_close_cleans_up_client(self) -> None:
        """Test that close properly cleans up HTTP client."""
        source = WhiteHouseSource()
        _ = source.client  # Initialize client
        assert source._client is not None
        source.close()
        assert source._client is None