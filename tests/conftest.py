"""Pytest configuration and fixtures."""

import pytest
from fastapi.testclient import TestClient

from src.api.main import app


@pytest.fixture
def client():
    """Create test client."""
    return TestClient(app)


@pytest.fixture
def sample_dataset():
    """Sample dataset for testing."""
    return {
        "name": "test-dataset",
        "source": "test",
        "description": "Test dataset",
        "tags": ["test", "sample"],
    }
