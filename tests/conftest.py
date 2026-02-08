"""Pytest configuration and fixtures."""

import pytest
from hypothesis import settings, Verbosity

# Configure Hypothesis for property-based testing
settings.register_profile("default", max_examples=100, verbosity=Verbosity.normal)
settings.register_profile("ci", max_examples=1000, verbosity=Verbosity.verbose)
settings.load_profile("default")


@pytest.fixture
def mock_window_handle():
    """Provides a mock window handle for testing."""
    return "mock_window_handle_12345"


@pytest.fixture
def sample_rectangle():
    """Provides a sample Rectangle for testing."""
    from src.models import Rectangle
    return Rectangle(x=100, y=100, width=1280, height=720)
