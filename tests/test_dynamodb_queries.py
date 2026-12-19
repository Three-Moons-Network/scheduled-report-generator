"""Tests for the DynamoDB query helpers."""

from __future__ import annotations

import time
from unittest.mock import MagicMock

import pytest

from src.dynamodb_queries import DynamoDBQueryHelper


@pytest.fixture
def new_york_time(monkeypatch):
    """Run with a local timezone that is not UTC."""
    monkeypatch.setenv("TZ", "America/New_York")
    time.tzset()
    yield
    monkeypatch.undo()
    time.tzset()


def test_orders_cutoff_does_not_depend_on_local_timezone(new_york_time):
    """The window starts exactly N hours ago, whatever the host timezone."""
    resource = MagicMock()
    resource.Table.return_value.scan.return_value = {"Items": []}

    DynamoDBQueryHelper(resource).get_orders_in_window(hours=24)

    condition = resource.Table.return_value.scan.call_args.kwargs["FilterExpression"]
    cutoff = condition.get_expression()["values"][1]
    assert cutoff == pytest.approx(time.time() - 24 * 3600, abs=5)
