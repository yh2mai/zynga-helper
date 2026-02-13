"""Display Manager component for Card Game Helper."""

import logging
import tkinter as tk
from tkinter import font as tkfont
import threading
from typing import Optional, Tuple


logger = logging.getLogger(__name__)


class DisplayManager:
    """Manages recommendation overlay display."""
    
    def __init__(
        self, 
        display_position: Optional[Tuple[int, int]] = None,
        display_timeout: int = 30
    ):
        """
        Initialize Display Manager.
        
        Args:
            display_position: Optional (x, y) position for overlay. If None, uses default position.
            display_timeout: Timeout in seconds before recommendation auto-clears (default: 30)
        """
        self.display_position = display_position or (100, 100)
        self.display_timeout = display_timeout
        self.overlay_window: Optional[tk.Toplevel] = None
        self.current_recommendation: Optional[str] = None
        self.timeout_timer: Optional[threading.Timer] = None
        self._lock = threading.Lock()
        
        logger.info(f"DisplayManager initialized with position={self.display_position}, timeout={self.display_timeout}s")
    
    def show_recommendation(self, text: str) -> None:
        """
        Displays recommendation in overlay.
        
        Args:
            text: Recommendation text to display
        """
        with self._lock:
            logger.info(f"Showing recommendation: {text}")
            self.current_recommendation = text
            
            # Cancel existing timeout timer if any
            if self.timeout_timer:
                self.timeout_timer.cancel()
            
            # Create or update overlay
            self._create_overlay()
            
            # Start timeout timer
            self._start_timeout_timer()
    
    def clear_recommendation(self) -> None:
        """Clears current recommendation."""
        with self._lock:
            logger.info("Clearing recommendation")
            
            # Cancel timeout timer
            if self.timeout_timer:
                self.timeout_timer.cancel()
                self.timeout_timer = None
            
            # Hide overlay window
            if self.overlay_window:
                try:
                    self.overlay_window.withdraw()
                except tk.TclError:
                    # Window may already be destroyed
                    pass
            
            self.current_recommendation = None
    
    def _create_overlay(self) -> None:
        """Creates transparent overlay window."""
        try:
            if self.overlay_window is None:
                # Create new overlay window
                self.overlay_window = tk.Toplevel()
                self.overlay_window.title("Card Game Helper")
                
                # Make window transparent and topmost
                self.overlay_window.attributes('-topmost', True)
                self.overlay_window.attributes('-alpha', 0.9)
                
                # Remove window decorations
                self.overlay_window.overrideredirect(True)
                
                # Set position
                self.overlay_window.geometry(f"+{self.display_position[0]}+{self.display_position[1]}")
                
                # Create label for text
                self.label = tk.Label(
                    self.overlay_window,
                    text="",
                    font=tkfont.Font(family="Arial", size=14, weight="bold"),
                    bg="#2C3E50",
                    fg="#ECF0F1",
                    padx=20,
                    pady=15,
                    relief=tk.RAISED,
                    borderwidth=2
                )
                self.label.pack()
                
                logger.debug("Overlay window created")
            
            # Update text
            self.label.config(text=self.current_recommendation)
            
            # Show window
            self.overlay_window.deiconify()
            self.overlay_window.lift()
            
        except Exception as e:
            logger.error(f"Error creating overlay: {e}", exc_info=True)
    
    def _start_timeout_timer(self) -> None:
        """Starts timeout timer to auto-clear recommendation."""
        def timeout_callback():
            logger.debug(f"Recommendation timeout after {self.display_timeout}s")
            self.clear_recommendation()
        
        self.timeout_timer = threading.Timer(self.display_timeout, timeout_callback)
        self.timeout_timer.daemon = True
        self.timeout_timer.start()
        logger.debug(f"Timeout timer started for {self.display_timeout}s")
    
    def show_error(self, message: str) -> None:
        """
        Displays an error message to the user.
        
        Args:
            message: Error message to display
        """
        logger.error(f"Showing error to user: {message}")
        self.show_recommendation(f"❌ ERROR: {message}")
    
    def show_warning(self, message: str) -> None:
        """
        Displays a warning message to the user.
        
        Args:
            message: Warning message to display
        """
        logger.warning(f"Showing warning to user: {message}")
        self.show_recommendation(f"⚠️ WARNING: {message}")
    
    def set_display_position(self, position: Tuple[int, int]) -> None:
        """
        Updates the display position for the overlay.
        
        Args:
            position: New (x, y) position tuple
        """
        with self._lock:
            logger.info(f"Updating display position to {position}")
            self.display_position = position
            
            # Update overlay window position if it exists
            if self.overlay_window:
                try:
                    self.overlay_window.geometry(f"+{position[0]}+{position[1]}")
                except tk.TclError:
                    pass
    
    def set_display_timeout(self, timeout: int) -> None:
        """
        Updates the display timeout duration.
        
        Args:
            timeout: New timeout in seconds
        """
        logger.info(f"Updating display timeout to {timeout}s")
        self.display_timeout = timeout
    
    def destroy(self) -> None:
        """Cleanup resources."""
        with self._lock:
            logger.info("Destroying DisplayManager")
            
            # Cancel timer
            if self.timeout_timer:
                self.timeout_timer.cancel()
            
            # Destroy window
            if self.overlay_window:
                try:
                    self.overlay_window.destroy()
                except tk.TclError:
                    pass
                self.overlay_window = None
