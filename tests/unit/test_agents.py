"""Unit tests for agents."""

import pytest

from src.agents import TrendDiscoveryAgent


def test_trend_discovery_agent():
    """Test trend discovery agent initialization."""
    agent = TrendDiscoveryAgent()
    assert agent is not None
