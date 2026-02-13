"""Configuration dialog for Card Game Helper."""

import tkinter as tk
from tkinter import ttk, messagebox
import logging
from typing import Optional, Callable, List
from src.models import AppConfig

logger = logging.getLogger(__name__)


class ConfigDialog:
    """Configuration dialog for managing application settings."""
    
    def __init__(self, parent: tk.Tk):
        """
        Initialize the configuration dialog.
        
        Args:
            parent: Parent window
        """
        self.parent = parent
        self.dialog: Optional[tk.Toplevel] = None
        self.result: Optional[AppConfig] = None
        
        # Callbacks
        self.on_save_callback: Optional[Callable[[AppConfig], None]] = None
        
        # Available options (to be set by application)
        self.available_providers: List[str] = ['openai', 'claude', 'gemini']
        self.available_adapters: List[str] = []
        
        # Form variables
        self.provider_var: Optional[tk.StringVar] = None
        self.adapter_var: Optional[tk.StringVar] = None
        self.api_key_var: Optional[tk.StringVar] = None
        self.display_x_var: Optional[tk.IntVar] = None
        self.display_y_var: Optional[tk.IntVar] = None
        self.timeout_var: Optional[tk.IntVar] = None
        
        logger.info("ConfigDialog initialized")
    
    def show(self, current_config: AppConfig, api_key: str = "") -> Optional[AppConfig]:
        """
        Show the configuration dialog.
        
        Args:
            current_config: Current application configuration
            api_key: Current API key (retrieved from secure storage)
            
        Returns:
            Updated AppConfig if saved, None if cancelled
        """
        # Create modal dialog
        self.dialog = tk.Toplevel(self.parent)
        self.dialog.title("Configuration")
        self.dialog.geometry("500x550")
        self.dialog.resizable(False, False)
        self.dialog.transient(self.parent)
        self.dialog.grab_set()
        
        # Center dialog on parent
        self._center_dialog()
        
        # Initialize form variables with current values
        self.provider_var = tk.StringVar(value=current_config.llm_provider)
        self.adapter_var = tk.StringVar(value=current_config.active_adapter)
        self.api_key_var = tk.StringVar(value=api_key)
        self.display_x_var = tk.IntVar(value=current_config.display_position[0])
        self.display_y_var = tk.IntVar(value=current_config.display_position[1])
        self.timeout_var = tk.IntVar(value=current_config.display_timeout)
        
        # Setup UI
        self._setup_ui()
        
        # Wait for dialog to close
        self.dialog.wait_window()
        
        return self.result
    
    def _center_dialog(self):
        """Center the dialog on the parent window."""
        self.dialog.update_idletasks()
        
        # Get parent position and size
        parent_x = self.parent.winfo_x()
        parent_y = self.parent.winfo_y()
        parent_width = self.parent.winfo_width()
        parent_height = self.parent.winfo_height()
        
        # Get dialog size
        dialog_width = self.dialog.winfo_width()
        dialog_height = self.dialog.winfo_height()
        
        # Calculate center position
        x = parent_x + (parent_width - dialog_width) // 2
        y = parent_y + (parent_height - dialog_height) // 2
        
        self.dialog.geometry(f"+{x}+{y}")
    
    def _setup_ui(self):
        """Setup all UI components."""
        # Main container with padding
        main_frame = ttk.Frame(self.dialog, padding="20")
        main_frame.pack(fill="both", expand=True)
        
        # Title
        title_label = tk.Label(
            main_frame,
            text="Configuration",
            font=("Arial", 16, "bold"),
            fg="#2c3e50"
        )
        title_label.pack(pady=(0, 20))
        
        # Create scrollable frame for settings
        canvas = tk.Canvas(main_frame, highlightthickness=0)
        scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # LLM Provider Section
        self._create_provider_section(scrollable_frame)
        
        # API Credentials Section
        self._create_api_credentials_section(scrollable_frame)
        
        # Game Adapter Section
        self._create_adapter_section(scrollable_frame)
        
        # Display Settings Section
        self._create_display_settings_section(scrollable_frame)
        
        # Pack canvas and scrollbar
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Button frame
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill="x", pady=(20, 0))
        
        # Cancel button
        cancel_button = tk.Button(
            button_frame,
            text="Cancel",
            command=self._on_cancel,
            bg="#95a5a6",
            fg="white",
            font=("Arial", 11, "bold"),
            width=12,
            height=2,
            cursor="hand2"
        )
        cancel_button.pack(side="left", padx=(0, 10))
        
        # Save button
        save_button = tk.Button(
            button_frame,
            text="Save",
            command=self._on_save,
            bg="#27ae60",
            fg="white",
            font=("Arial", 11, "bold"),
            width=12,
            height=2,
            cursor="hand2"
        )
        save_button.pack(side="left")
        
        logger.debug("Configuration dialog UI created")
    
    def _create_provider_section(self, parent: ttk.Frame):
        """Create LLM provider selection section."""
        section_frame = ttk.LabelFrame(
            parent,
            text="LLM Provider",
            padding="10"
        )
        section_frame.pack(fill="x", pady=(0, 15))
        
        # Provider dropdown
        provider_label = tk.Label(
            section_frame,
            text="Select Provider:",
            font=("Arial", 10)
        )
        provider_label.pack(anchor="w", pady=(0, 5))
        
        provider_combo = ttk.Combobox(
            section_frame,
            textvariable=self.provider_var,
            values=self.available_providers,
            state="readonly",
            width=30
        )
        provider_combo.pack(fill="x")
        
        # Info text
        info_label = tk.Label(
            section_frame,
            text="Choose your preferred LLM provider for game analysis",
            font=("Arial", 8),
            fg="#7f8c8d"
        )
        info_label.pack(anchor="w", pady=(5, 0))
    
    def _create_api_credentials_section(self, parent: ttk.Frame):
        """Create API credentials input section."""
        section_frame = ttk.LabelFrame(
            parent,
            text="API Credentials",
            padding="10"
        )
        section_frame.pack(fill="x", pady=(0, 15))
        
        # API Key input
        api_key_label = tk.Label(
            section_frame,
            text="API Key:",
            font=("Arial", 10)
        )
        api_key_label.pack(anchor="w", pady=(0, 5))
        
        api_key_entry = ttk.Entry(
            section_frame,
            textvariable=self.api_key_var,
            show="*",
            width=40
        )
        api_key_entry.pack(fill="x")
        
        # Info text
        info_label = tk.Label(
            section_frame,
            text="Your API key is stored securely in Windows Credential Manager",
            font=("Arial", 8),
            fg="#7f8c8d"
        )
        info_label.pack(anchor="w", pady=(5, 0))
    
    def _create_adapter_section(self, parent: ttk.Frame):
        """Create game adapter selection section."""
        section_frame = ttk.LabelFrame(
            parent,
            text="Game Adapter",
            padding="10"
        )
        section_frame.pack(fill="x", pady=(0, 15))
        
        # Adapter dropdown
        adapter_label = tk.Label(
            section_frame,
            text="Select Game:",
            font=("Arial", 10)
        )
        adapter_label.pack(anchor="w", pady=(0, 5))
        
        adapter_combo = ttk.Combobox(
            section_frame,
            textvariable=self.adapter_var,
            values=self.available_adapters,
            state="readonly",
            width=30
        )
        adapter_combo.pack(fill="x")
        
        # Info text
        info_label = tk.Label(
            section_frame,
            text="Choose which card game to monitor",
            font=("Arial", 8),
            fg="#7f8c8d"
        )
        info_label.pack(anchor="w", pady=(5, 0))
    
    def _create_display_settings_section(self, parent: ttk.Frame):
        """Create display position and timeout settings section."""
        section_frame = ttk.LabelFrame(
            parent,
            text="Display Settings",
            padding="10"
        )
        section_frame.pack(fill="x", pady=(0, 15))
        
        # Display position
        position_label = tk.Label(
            section_frame,
            text="Display Position:",
            font=("Arial", 10, "bold")
        )
        position_label.pack(anchor="w", pady=(0, 5))
        
        # X coordinate
        x_frame = ttk.Frame(section_frame)
        x_frame.pack(fill="x", pady=(0, 5))
        
        x_label = tk.Label(
            x_frame,
            text="X:",
            font=("Arial", 9),
            width=3
        )
        x_label.pack(side="left")
        
        x_spinbox = ttk.Spinbox(
            x_frame,
            from_=0,
            to=3840,
            textvariable=self.display_x_var,
            width=10
        )
        x_spinbox.pack(side="left", padx=(5, 0))
        
        x_info = tk.Label(
            x_frame,
            text="pixels from left edge",
            font=("Arial", 8),
            fg="#7f8c8d"
        )
        x_info.pack(side="left", padx=(10, 0))
        
        # Y coordinate
        y_frame = ttk.Frame(section_frame)
        y_frame.pack(fill="x", pady=(0, 10))
        
        y_label = tk.Label(
            y_frame,
            text="Y:",
            font=("Arial", 9),
            width=3
        )
        y_label.pack(side="left")
        
        y_spinbox = ttk.Spinbox(
            y_frame,
            from_=0,
            to=2160,
            textvariable=self.display_y_var,
            width=10
        )
        y_spinbox.pack(side="left", padx=(5, 0))
        
        y_info = tk.Label(
            y_frame,
            text="pixels from top edge",
            font=("Arial", 8),
            fg="#7f8c8d"
        )
        y_info.pack(side="left", padx=(10, 0))
        
        # Timeout setting
        timeout_label = tk.Label(
            section_frame,
            text="Display Timeout:",
            font=("Arial", 10, "bold")
        )
        timeout_label.pack(anchor="w", pady=(10, 5))
        
        timeout_frame = ttk.Frame(section_frame)
        timeout_frame.pack(fill="x")
        
        timeout_spinbox = ttk.Spinbox(
            timeout_frame,
            from_=5,
            to=120,
            textvariable=self.timeout_var,
            width=10
        )
        timeout_spinbox.pack(side="left")
        
        timeout_info = tk.Label(
            timeout_frame,
            text="seconds (how long recommendations stay visible)",
            font=("Arial", 8),
            fg="#7f8c8d"
        )
        timeout_info.pack(side="left", padx=(10, 0))
    
    def _on_save(self):
        """Handle Save button click."""
        logger.info("Save button clicked in configuration dialog")
        
        # Validate inputs
        if not self._validate_inputs():
            return
        
        # Create updated config
        updated_config = AppConfig(
            llm_provider=self.provider_var.get(),
            api_key=self.api_key_var.get(),
            active_adapter=self.adapter_var.get(),
            display_position=(self.display_x_var.get(), self.display_y_var.get()),
            display_timeout=self.timeout_var.get(),
            poll_interval=0.1,  # Keep default
            log_level='INFO'  # Keep default
        )
        
        self.result = updated_config
        
        # Call save callback if set
        if self.on_save_callback:
            try:
                self.on_save_callback(updated_config)
            except Exception as e:
                logger.error(f"Error in save callback: {e}")
                messagebox.showerror(
                    "Error",
                    f"Failed to save configuration:\n{str(e)}"
                )
                return
        
        # Close dialog
        self.dialog.destroy()
        logger.info("Configuration saved and dialog closed")
    
    def _on_cancel(self):
        """Handle Cancel button click."""
        logger.info("Cancel button clicked in configuration dialog")
        self.result = None
        self.dialog.destroy()
    
    def _validate_inputs(self) -> bool:
        """
        Validate user inputs.
        
        Returns:
            True if all inputs are valid, False otherwise
        """
        # Validate provider selection
        if not self.provider_var.get():
            messagebox.showerror(
                "Validation Error",
                "Please select an LLM provider"
            )
            return False
        
        # Validate API key
        if not self.api_key_var.get().strip():
            messagebox.showerror(
                "Validation Error",
                "Please enter an API key"
            )
            return False
        
        # Validate adapter selection
        if not self.adapter_var.get():
            messagebox.showerror(
                "Validation Error",
                "Please select a game adapter"
            )
            return False
        
        # Validate display position
        try:
            x = self.display_x_var.get()
            y = self.display_y_var.get()
            if x < 0 or y < 0:
                raise ValueError("Position values must be non-negative")
        except Exception as e:
            messagebox.showerror(
                "Validation Error",
                f"Invalid display position: {str(e)}"
            )
            return False
        
        # Validate timeout
        try:
            timeout = self.timeout_var.get()
            if timeout < 5 or timeout > 120:
                raise ValueError("Timeout must be between 5 and 120 seconds")
        except Exception as e:
            messagebox.showerror(
                "Validation Error",
                f"Invalid timeout value: {str(e)}"
            )
            return False
        
        return True
    
    def set_available_providers(self, providers: List[str]):
        """
        Set the list of available LLM providers.
        
        Args:
            providers: List of provider names
        """
        self.available_providers = providers
        logger.debug(f"Available providers set: {providers}")
    
    def set_available_adapters(self, adapters: List[str]):
        """
        Set the list of available game adapters.
        
        Args:
            adapters: List of adapter names
        """
        self.available_adapters = adapters
        logger.debug(f"Available adapters set: {adapters}")
    
    def set_save_callback(self, callback: Callable[[AppConfig], None]):
        """
        Set the callback for Save button clicks.
        
        Args:
            callback: Function to call when Save is clicked
        """
        self.on_save_callback = callback
