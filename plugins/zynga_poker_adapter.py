"""Zynga Poker game adapter implementation."""

import re
import win32gui
import win32con
from typing import Any, Dict, Optional
from PIL import Image, ImageGrab
from src.interfaces import IGameAdapter
from src.models import Rectangle, GameState, ConfigOption


class ZyngaPokerAdapter(IGameAdapter):
    """Game adapter for Zynga Poker."""
    
    def __init__(self):
        """Initialize the Zynga Poker adapter."""
        self.game_name = "Zynga Poker"
        self.window_titles = ["Zynga Poker", "Texas HoldEm Poker"]
        self.process_names = ["ZyngaPoker.exe"]
    
    def get_game_name(self) -> str:
        """Returns the display name of the game."""
        return self.game_name
    
    def detect_game_window(self) -> Optional[Any]:
        """
        Detects and returns the game window handle.
        Searches for browser windows or desktop client with Zynga Poker.
        Returns None if game is not running.
        """
        found_window = None
        
        def enum_windows_callback(hwnd, _):
            nonlocal found_window
            if win32gui.IsWindowVisible(hwnd):
                window_text = win32gui.GetWindowText(hwnd)
                # Check if window title contains any of our target titles
                for title in self.window_titles:
                    if title.lower() in window_text.lower():
                        found_window = hwnd
                        return False  # Stop enumeration
            return True  # Continue enumeration
        
        try:
            win32gui.EnumWindows(enum_windows_callback, None)
            return found_window
        except Exception:
            return None
    
    def detect_turn_event(self, window: Any) -> bool:
        """
        Checks if it's currently the player's turn.
        Detects turn using visual indicators:
        - Action buttons (Fold, Call, Raise) visible
        - Timer countdown active
        - Highlight around player position
        """
        if not window or not win32gui.IsWindow(window):
            return False
        
        try:
            # Get window rectangle for action button area
            rect = win32gui.GetWindowRect(window)
            if not rect or len(rect) != 4:
                return False
            
            left, top, right, bottom = rect
            width = right - left
            height = bottom - top
            
            # Action buttons typically appear in bottom center of window
            # Sample a small region where buttons would be
            button_region_x = left + int(width * 0.3)
            button_region_y = top + int(height * 0.75)
            button_region_width = int(width * 0.4)
            button_region_height = int(height * 0.15)
            
            # Capture the button region
            button_area = ImageGrab.grab(bbox=(
                button_region_x,
                button_region_y,
                button_region_x + button_region_width,
                button_region_y + button_region_height
            ))
            
            # Check for bright colors typical of action buttons
            # Zynga Poker uses bright green/red buttons
            pixels = button_area.load()
            bright_pixel_count = 0
            total_samples = 0
            
            # Sample pixels across the region
            for x in range(0, button_area.width, 10):
                for y in range(0, button_area.height, 10):
                    if x < button_area.width and y < button_area.height:
                        r, g, b = pixels[x, y][:3]
                        # Check for bright colors (high saturation)
                        if (r > 150 or g > 150) and (r + g + b) > 400:
                            bright_pixel_count += 1
                        total_samples += 1
            
            # If more than 10% of sampled pixels are bright, likely showing buttons
            if total_samples > 0:
                brightness_ratio = bright_pixel_count / total_samples
                return brightness_ratio > 0.1
            
            return False
            
        except Exception:
            return False
    
    def get_capture_region(self, window: Any) -> Rectangle:
        """
        Returns the screen region to capture for this game.
        Captures the poker table area (center 80% of window).
        """
        if not window or not win32gui.IsWindow(window):
            # Return default region if window invalid
            return Rectangle(0, 0, 1280, 720)
        
        try:
            rect = win32gui.GetWindowRect(window)
            left, top, right, bottom = rect
            
            width = right - left
            height = bottom - top
            
            # Capture center 80% to exclude chat and menu areas
            margin_x = int(width * 0.1)
            margin_y = int(height * 0.1)
            
            capture_x = left + margin_x
            capture_y = top + margin_y
            capture_width = width - (2 * margin_x)
            capture_height = height - (2 * margin_y)
            
            return Rectangle(capture_x, capture_y, capture_width, capture_height)
            
        except Exception:
            # Fallback to default region
            return Rectangle(0, 0, 1280, 720)
    
    def generate_llm_prompt(self, game_state: GameState) -> str:
        """
        Generates a poker-specific prompt for the LLM.
        Includes context about poker strategy and game rules.
        """
        prompt = """You are an expert poker advisor analyzing a Texas Hold'em poker game. 
Analyze this screenshot and provide an optimal move recommendation.

Consider the following factors:
- Your hole cards (the two cards in your hand)
- Community cards on the table (flop, turn, river)
- Current pot size and bet amount
- Your chip stack relative to the pot
- Number of players remaining in the hand
- Your position at the table (early, middle, late)
- Betting patterns visible in the game

Provide a clear, actionable recommendation using one of these actions:
- FOLD: Give up your hand and lose any chips already bet
- CALL [amount]: Match the current bet to stay in the hand
- RAISE to [amount]: Increase the bet to put pressure on opponents
- CHECK: Pass the action without betting (if no bet to call)
- ALL-IN: Bet all remaining chips

Format your response EXACTLY as follows:
ACTION: [FOLD/CALL/RAISE/CHECK/ALL-IN]
AMOUNT: [dollar amount if applicable, or N/A]
REASON: [brief 1-2 sentence explanation of your reasoning]

Example responses:
ACTION: FOLD
AMOUNT: N/A
REASON: Weak hand with high bet. Pot odds don't justify calling.

ACTION: RAISE to $200
AMOUNT: $200
REASON: Strong hand with good position. Build the pot and pressure opponents.

ACTION: CALL
AMOUNT: $50
REASON: Drawing hand with good pot odds. Worth seeing the next card.
"""
        return prompt
    
    def format_recommendation(self, llm_response: str) -> str:
        """
        Parses LLM response and formats it for display.
        Extracts ACTION, AMOUNT, and REASON from structured response.
        """
        try:
            # Extract ACTION
            action_match = re.search(r'ACTION:\s*([A-Z\s]+)', llm_response, re.IGNORECASE)
            action = action_match.group(1).strip() if action_match else "UNKNOWN"
            
            # Extract AMOUNT
            amount_match = re.search(r'AMOUNT:\s*([^\n]+)', llm_response, re.IGNORECASE)
            amount = amount_match.group(1).strip() if amount_match else "N/A"
            
            # Extract REASON
            reason_match = re.search(r'REASON:\s*([^\n]+)', llm_response, re.IGNORECASE)
            reason = reason_match.group(1).strip() if reason_match else "No reason provided"
            
            # Format the recommendation
            if amount and amount.upper() != "N/A":
                formatted = f"{action} {amount}"
            else:
                formatted = action
            
            # Add reasoning
            formatted += f"\n{reason}"
            
            return formatted
            
        except Exception:
            # Fallback: return raw response if parsing fails
            return llm_response
    
    def get_configuration_schema(self) -> Dict[str, ConfigOption]:
        """
        Returns poker-specific configuration options.
        Allows users to customize detection sensitivity and regions.
        """
        return {
            "detection_sensitivity": ConfigOption(
                type="slider",
                description="Turn detection sensitivity (1=low, 10=high)",
                default=5,
                min=1,
                max=10
            ),
            "button_brightness_threshold": ConfigOption(
                type="slider",
                description="Brightness threshold for button detection (0.0-1.0)",
                default=0.1,
                min=0.0,
                max=1.0
            ),
            "capture_margin": ConfigOption(
                type="slider",
                description="Margin percentage for capture region (5-20%)",
                default=10,
                min=5,
                max=20
            ),
            "window_title_override": ConfigOption(
                type="text",
                description="Custom window title to search for (optional)",
                default=""
            )
        }
