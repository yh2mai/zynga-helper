"""Main window UI for Card Game Helper."""

import tkinter as tk
from tkinter import ttk, messagebox
import logging
from typing import Optional, Callable

logger = logging.getLogger(__name__)


class MainWindow:
    """Main application window with Start/Stop controls and status display."""
    
    def __init__(self, root: tk.Tk):
        """
        Initialize the main window.
        
        Args:
            root: The root Tk window
        """
        self.root = root
        self.root.title("Card Game Helper")
        self.root.geometry("500x400")
        self.root.resizable(False, False)
        
        # Callbacks (to be set by application)
        self.on_start_callback: Optional[Callable[[], None]] = None
        self.on_stop_callback: Optional[Callable[[], None]] = None
        self.on_close_callback: Optional[Callable[[], None]] = None
        self.on_config_callback: Optional[Callable[[], None]] = None
        
        # UI state
        self._is_monitoring = False
        
        # Setup UI components
        self._setup_ui()
        
        # Handle window close event (minimize to tray)
        self.root.protocol("WM_DELETE_WINDOW", self._on_window_close)
        
        logger.info("Main window initialized")
    
    def _setup_ui(self):
        """Setup all UI components."""
        # Main container with padding
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.pack(fill="both", expand=True)
        
        # Title
        title_label = tk.Label(
            main_frame,
            text="Card Game Helper",
            font=("Arial", 18, "bold"),
            fg="#2c3e50"
        )
        title_label.pack(pady=(0, 20))
        
        # Status section
        status_frame = ttk.LabelFrame(
            main_frame,
            text="Status",
            padding="15"
        )
        status_frame.pack(fill="x", pady=(0, 20))
        
        # Status indicator label
        self.status_label = tk.Label(
            status_frame,
            text="Stopped",
            font=("Arial", 14, "bold"),
            fg="#e74c3c",
            bg="#ecf0f1",
            width=20,
            height=2,
            relief="solid",
            borderwidth=1
        )
        self.status_label.pack()
        
        # Game info section
        game_frame = ttk.LabelFrame(
            main_frame,
            text="Game Information",
            padding="15"
        )
        game_frame.pack(fill="x", pady=(0, 20))
        
        # Active game label
        self.game_label = tk.Label(
            game_frame,
            text="No game selected",
            font=("Arial", 10),
            fg="#7f8c8d"
        )
        self.game_label.pack()
        
        # Control buttons section
        control_frame = ttk.Frame(main_frame)
        control_frame.pack(fill="x", pady=(0, 20))
        
        # Start button
        self.start_button = tk.Button(
            control_frame,
            text="Start",
            command=self._on_start_clicked,
            bg="#27ae60",
            fg="white",
            font=("Arial", 14, "bold"),
            width=15,
            height=2,
            cursor="hand2",
            relief="raised",
            borderwidth=2
        )
        self.start_button.pack(side="left", padx=(0, 10), expand=True)
        
        # Stop button
        self.stop_button = tk.Button(
            control_frame,
            text="Stop",
            command=self._on_stop_clicked,
            bg="#e74c3c",
            fg="white",
            font=("Arial", 14, "bold"),
            width=15,
            height=2,
            cursor="hand2",
            relief="raised",
            borderwidth=2,
            state="disabled"
        )
        self.stop_button.pack(side="left", expand=True)
        
        # Configuration button
        config_button = tk.Button(
            main_frame,
            text="Configuration",
            command=self._on_config_clicked,
            bg="#3498db",
            fg="white",
            font=("Arial", 11, "bold"),
            width=20,
            height=1,
            cursor="hand2",
            relief="raised",
            borderwidth=2
        )
        config_button.pack(pady=(0, 10))
        
        # Info text
        info_label = tk.Label(
            main_frame,
            text="Click Start to begin monitoring your game.\n"
                 "The helper will detect your turn and provide recommendations.",
            font=("Arial", 9),
            fg="#7f8c8d",
            justify="center"
        )
        info_label.pack(pady=(10, 0))
        
        logger.debug("UI components created")
    
    def _on_start_clicked(self):
        """Handle Start button click."""
        logger.info("Start button clicked")
        
        if self.on_start_callback:
            try:
                self.on_start_callback()
                # Update UI state (will be confirmed by set_monitoring_state)
            except Exception as e:
                logger.error(f"Error in start callback: {e}")
                messagebox.showerror(
                    "Error",
                    f"Failed to start monitoring:\n{str(e)}"
                )
    
    def _on_stop_clicked(self):
        """Handle Stop button click."""
        logger.info("Stop button clicked")
        
        if self.on_stop_callback:
            try:
                self.on_stop_callback()
                # Update UI state (will be confirmed by set_monitoring_state)
            except Exception as e:
                logger.error(f"Error in stop callback: {e}")
                messagebox.showerror(
                    "Error",
                    f"Failed to stop monitoring:\n{str(e)}"
                )
    
    def _on_config_clicked(self):
        """Handle Configuration button click."""
        logger.info("Configuration button clicked")
        
        if self.on_config_callback:
            try:
                self.on_config_callback()
            except Exception as e:
                logger.error(f"Error in config callback: {e}")
                messagebox.showerror(
                    "Error",
                    f"Failed to open configuration:\n{str(e)}"
                )
    
    def _on_window_close(self):
        """Handle window close event (minimize to tray instead of exit)."""
        logger.info("Window close requested - minimizing to tray")
        
        if self.on_close_callback:
            try:
                self.on_close_callback()
            except Exception as e:
                logger.error(f"Error in close callback: {e}")
        
        # Hide the window (minimize to tray)
        self.root.withdraw()
    
    def set_monitoring_state(self, is_monitoring: bool):
        """
        Update UI to reflect monitoring state.
        
        Args:
            is_monitoring: True if monitoring is active, False otherwise
        """
        self._is_monitoring = is_monitoring
        
        if is_monitoring:
            # Monitoring active
            self.status_label.config(
                text="Running",
                fg="#27ae60",
                bg="#d5f4e6"
            )
            self.start_button.config(state="disabled")
            self.stop_button.config(state="normal")
            logger.debug("UI state updated: monitoring active")
        else:
            # Monitoring stopped
            self.status_label.config(
                text="Stopped",
                fg="#e74c3c",
                bg="#ecf0f1"
            )
            self.start_button.config(state="normal")
            self.stop_button.config(state="disabled")
            logger.debug("UI state updated: monitoring stopped")
    
    def set_active_game(self, game_name: Optional[str]):
        """
        Update the active game display.
        
        Args:
            game_name: Name of the active game, or None if no game selected
        """
        if game_name:
            self.game_label.config(
                text=f"Active Game: {game_name}",
                fg="#2c3e50"
            )
            logger.debug(f"Active game updated: {game_name}")
        else:
            self.game_label.config(
                text="No game selected",
                fg="#7f8c8d"
            )
            logger.debug("Active game cleared")
    
    def set_start_callback(self, callback: Callable[[], None]):
        """
        Set the callback for Start button clicks.
        
        Args:
            callback: Function to call when Start is clicked
        """
        self.on_start_callback = callback
    
    def set_stop_callback(self, callback: Callable[[], None]):
        """
        Set the callback for Stop button clicks.
        
        Args:
            callback: Function to call when Stop is clicked
        """
        self.on_stop_callback = callback
    
    def set_close_callback(self, callback: Callable[[], None]):
        """
        Set the callback for window close events.
        
        Args:
            callback: Function to call when window is closed
        """
        self.on_close_callback = callback
    
    def set_config_callback(self, callback: Callable[[], None]):
        """
        Set the callback for Configuration button clicks.
        
        Args:
            callback: Function to call when Configuration is clicked
        """
        self.on_config_callback = callback
    
    def show(self):
        """Show the main window."""
        self.root.deiconify()
        self.root.lift()
        logger.debug("Main window shown")
    
    def hide(self):
        """Hide the main window."""
        self.root.withdraw()
        logger.debug("Main window hidden")
    
    def destroy(self):
        """Destroy the main window."""
        self.root.destroy()
        logger.info("Main window destroyed")
