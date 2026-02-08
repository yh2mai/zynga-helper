"""Core interfaces for Card Game Helper."""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional
from src.models import Rectangle, GameState, ConfigOption


class IGameAdapter(ABC):
    """Interface for game-specific adapter implementations."""
    
    @abstractmethod
    def get_game_name(self) -> str:
        """Returns the display name of the game (e.g., 'Zynga Poker')."""
        pass
    
    @abstractmethod
    def detect_game_window(self) -> Optional[Any]:
        """
        Detects and returns the game window handle.
        Returns None if game is not running.
        """
        pass
    
    @abstractmethod
    def detect_turn_event(self, window: Any) -> bool:
        """
        Checks if it's currently the player's turn.
        Returns True if turn detected, False otherwise.
        """
        pass
    
    @abstractmethod
    def get_capture_region(self, window: Any) -> Rectangle:
        """
        Returns the screen region to capture for this game.
        Rectangle contains (x, y, width, height).
        """
        pass
    
    @abstractmethod
    def generate_llm_prompt(self, game_state: GameState) -> str:
        """
        Generates a game-specific prompt for the LLM.
        Includes context about game rules and optimal strategies.
        """
        pass
    
    @abstractmethod
    def format_recommendation(self, llm_response: str) -> str:
        """
        Parses LLM response and formats it for display.
        Returns user-friendly action text (e.g., "FOLD", "RAISE to $200").
        """
        pass
    
    @abstractmethod
    def get_configuration_schema(self) -> Dict[str, ConfigOption]:
        """
        Returns game-specific configuration options.
        Allows users to customize adapter behavior.
        """
        pass
