"""Tests to verify project structure and core interfaces."""

import pytest
from src.models import Rectangle, GameState, Recommendation, AppConfig, ConfigOption
from src.interfaces import IGameAdapter
from datetime import datetime
from PIL import Image


def test_rectangle_creation():
    """Test Rectangle data model creation."""
    rect = Rectangle(x=100, y=100, width=1280, height=720)
    assert rect.x == 100
    assert rect.y == 100
    assert rect.width == 1280
    assert rect.height == 720


def test_app_config_creation():
    """Test AppConfig data model creation."""
    config = AppConfig(
        llm_provider="OpenAI",
        api_key="test-key",
        active_adapter="Zynga Poker",
        display_position=(100, 100),
        display_timeout=30,
        poll_interval=0.1,
        log_level="INFO"
    )
    assert config.llm_provider == "OpenAI"
    assert config.display_timeout == 30


def test_config_option_creation():
    """Test ConfigOption data model creation."""
    option = ConfigOption(
        type="slider",
        description="Test option",
        default=5,
        min=1,
        max=10
    )
    assert option.type == "slider"
    assert option.default == 5
    assert option.min == 1
    assert option.max == 10


def test_recommendation_creation():
    """Test Recommendation data model creation."""
    rec = Recommendation(
        action="FOLD",
        reasoning="Weak hand",
        confidence=0.85,
        timestamp=datetime.now()
    )
    assert rec.action == "FOLD"
    assert rec.confidence == 0.85


def test_game_state_creation():
    """Test GameState data model creation."""
    img = Image.new('RGB', (1280, 720), color='red')
    state = GameState(
        screenshot=img,
        timestamp=datetime.now(),
        window_handle="test_handle",
        metadata={"test": "data"}
    )
    assert state.screenshot.size == (1280, 720)
    assert state.metadata["test"] == "data"


def test_igame_adapter_interface_methods():
    """Verify IGameAdapter interface has all required methods."""
    required_methods = [
        'get_game_name',
        'detect_game_window',
        'detect_turn_event',
        'get_capture_region',
        'generate_llm_prompt',
        'format_recommendation',
        'get_configuration_schema'
    ]
    
    for method in required_methods:
        assert hasattr(IGameAdapter, method), f"IGameAdapter missing method: {method}"


def test_igame_adapter_is_abstract():
    """Verify IGameAdapter cannot be instantiated directly."""
    with pytest.raises(TypeError):
        IGameAdapter()
