"""Core data models for Card Game Helper."""

from dataclasses import dataclass
from datetime import datetime
from typing import Any, Dict, Optional, Tuple
from PIL import Image


@dataclass
class Rectangle:
    """Screen region coordinates."""
    x: int
    y: int
    width: int
    height: int


@dataclass
class GameState:
    """Captured game state."""
    screenshot: Image.Image
    timestamp: datetime
    window_handle: Any
    metadata: Dict[str, Any]


@dataclass
class Recommendation:
    """LLM-generated recommendation."""
    action: str
    reasoning: str
    confidence: float
    timestamp: datetime


@dataclass
class AppConfig:
    """Application configuration."""
    llm_provider: str
    api_key: str
    active_adapter: str
    display_position: Tuple[int, int]
    display_timeout: int
    poll_interval: float
    log_level: str


@dataclass
class ConfigOption:
    """Game adapter configuration option."""
    type: str  # "slider", "text", "checkbox", "region_selector"
    description: str
    default: Any
    min: Optional[Any] = None
    max: Optional[Any] = None
