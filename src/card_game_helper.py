"""Main application class for Card Game Helper."""

import logging
import tkinter as tk
from typing import List, Optional, Type
from src.interfaces import IGameAdapter
from src.game_monitor import GameMonitor
from src.screenshot_capturer import ScreenshotCapturer
from src.llm_analyzer import LLMAnalyzer
from src.display_manager import DisplayManager
from src.config_manager import ConfigManager, ConfigError
from src.adapter_loader import AdapterLoader
from src.error_handler import ErrorHandler, GameDetectionError, AdapterError
from src.logging_config import Logger
from src.llm_provider import LLMProvider, OpenAIProvider, ClaudeProvider, GeminiProvider
from src.main_window import MainWindow
from src.system_tray import SystemTray
from src.config_dialog import ConfigDialog


logger = logging.getLogger(__name__)


class CardGameHelper:
    """Main application class that wires together all components."""
    
    def __init__(self):
        """Initialize CardGameHelper and all components."""
        logger.info("Initializing CardGameHelper")
        
        # Initialize configuration manager
        self.config_manager = ConfigManager()
        
        # Load configuration
        try:
            self.config = self.config_manager.load_config()
            logger.info(f"Configuration loaded: provider={self.config.llm_provider}, adapter={self.config.active_adapter}")
        except ConfigError as e:
            logger.warning(f"Failed to load config, using defaults: {e}")
            self.config = self.config_manager._get_default_config()
        
        # Initialize logger with configured log level
        self.logger_instance = Logger(self.config.log_level)
        
        # Initialize adapter loader
        self.adapter_loader = AdapterLoader()
        
        # Load available adapters
        try:
            self.available_adapters = self.adapter_loader.load_adapters()
            logger.info(f"Loaded {len(self.available_adapters)} adapter(s): {list(self.available_adapters.keys())}")
        except Exception as e:
            logger.error(f"Failed to load adapters: {e}")
            self.available_adapters = {}
        
        # Initialize current adapter
        self.current_adapter: Optional[IGameAdapter] = None
        self.current_adapter_name: Optional[str] = None
        
        # Initialize core components
        self.capturer = ScreenshotCapturer()
        self.display_manager = DisplayManager(
            display_position=self.config.display_position,
            display_timeout=self.config.display_timeout
        )
        
        # Initialize error handler
        self.error_handler = ErrorHandler(
            display_manager=self.display_manager,
            max_retries=2,
            base_backoff=1.0
        )
        
        # Initialize LLM components (will be set up when monitoring starts)
        self.llm_provider: Optional[LLMProvider] = None
        self.llm_analyzer: Optional[LLMAnalyzer] = None
        
        # Initialize game monitor (will be set up when adapter is loaded)
        self.game_monitor: Optional[GameMonitor] = None
        
        # Monitoring state
        self.is_monitoring = False
        
        # UI components (optional, set via setup_ui)
        self.root: Optional[tk.Tk] = None
        self.main_window: Optional[MainWindow] = None
        self.system_tray: Optional[SystemTray] = None
        self.config_dialog: Optional[ConfigDialog] = None
        
        # Load the active adapter from config
        if self.config.active_adapter:
            try:
                self.load_adapter(self.config.active_adapter)
            except Exception as e:
                logger.warning(f"Failed to load configured adapter '{self.config.active_adapter}': {e}")
        
        logger.info("CardGameHelper initialization complete")
    
    def setup_ui(self, root: Optional[tk.Tk] = None) -> MainWindow:
        """
        Set up the main window UI and wire callbacks.
        
        Args:
            root: Optional Tk root window. If not provided, creates a new one.
            
        Returns:
            The MainWindow instance
        """
        logger.info("Setting up UI")
        
        # Create root if not provided
        if root is None:
            self.root = tk.Tk()
        else:
            self.root = root
        
        # Create main window
        self.main_window = MainWindow(self.root)
        
        # Wire up callbacks
        self.main_window.set_start_callback(self._ui_start_monitoring)
        self.main_window.set_stop_callback(self._ui_stop_monitoring)
        self.main_window.set_close_callback(self._ui_window_closed)
        self.main_window.set_config_callback(self._ui_open_config)
        
        # Update UI with current state
        self.main_window.set_monitoring_state(self.is_monitoring)
        if self.current_adapter_name:
            self.main_window.set_active_game(self.current_adapter_name)
        
        # Create and start system tray
        self.system_tray = SystemTray()
        self.system_tray.set_start_callback(self._tray_start_monitoring)
        self.system_tray.set_stop_callback(self._tray_stop_monitoring)
        self.system_tray.set_show_callback(self._tray_show_window)
        self.system_tray.set_hide_callback(self._tray_hide_window)
        self.system_tray.set_exit_callback(self._tray_exit_application)
        self.system_tray.start()
        
        logger.info("UI setup complete")
        return self.main_window
    
    def _ui_start_monitoring(self):
        """UI callback for Start button."""
        logger.info("UI: Start monitoring requested")
        try:
            self.start_monitoring()
            self.main_window.set_monitoring_state(True)
            if self.system_tray:
                self.system_tray.set_monitoring_state(True)
        except Exception as e:
            logger.error(f"Failed to start monitoring: {e}")
            raise
    
    def _ui_stop_monitoring(self):
        """UI callback for Stop button."""
        logger.info("UI: Stop monitoring requested")
        try:
            self.stop_monitoring()
            self.main_window.set_monitoring_state(False)
            if self.system_tray:
                self.system_tray.set_monitoring_state(False)
        except Exception as e:
            logger.error(f"Failed to stop monitoring: {e}")
            raise
    
    def _ui_window_closed(self):
        """UI callback for window close event."""
        logger.info("UI: Window close requested (minimize to tray)")
        # Window will be hidden by MainWindow._on_window_close
        if self.system_tray:
            self.system_tray.set_window_visible(False)
    
    def _ui_open_config(self):
        """UI callback for Configuration button."""
        logger.info("UI: Configuration dialog requested")
        try:
            # Create config dialog if not exists
            if self.config_dialog is None:
                self.config_dialog = ConfigDialog(self.root)
                self.config_dialog.set_save_callback(self._on_config_saved)
            
            # Set available options
            self.config_dialog.set_available_providers(['openai', 'claude', 'gemini'])
            self.config_dialog.set_available_adapters(self.get_available_adapters())
            
            # Get current API key
            current_api_key = ""
            try:
                current_api_key = self.config_manager.get_api_key(self.config.llm_provider) or ""
            except ConfigError:
                pass
            
            # Show dialog
            result = self.config_dialog.show(self.config, current_api_key)
            
            if result:
                logger.info("Configuration updated via dialog")
        except Exception as e:
            logger.error(f"Error opening configuration dialog: {e}")
            raise
    
    def _on_config_saved(self, new_config):
        """
        Callback when configuration is saved from dialog.
        
        Args:
            new_config: Updated AppConfig object
        """
        logger.info("Processing configuration save")
        
        # Check if monitoring needs to be restarted
        provider_changed = new_config.llm_provider != self.config.llm_provider
        adapter_changed = new_config.active_adapter != self.config.active_adapter
        
        # Stop monitoring if active and provider/adapter changed
        was_monitoring = self.is_monitoring
        if was_monitoring and (provider_changed or adapter_changed):
            logger.info("Stopping monitoring due to configuration change")
            self.stop_monitoring()
            if self.main_window:
                self.main_window.set_monitoring_state(False)
            if self.system_tray:
                self.system_tray.set_monitoring_state(False)
        
        # Store API key securely
        if new_config.api_key:
            try:
                self.config_manager.set_api_key(new_config.llm_provider, new_config.api_key)
                logger.info(f"API key stored for {new_config.llm_provider}")
            except ConfigError as e:
                logger.error(f"Failed to store API key: {e}")
                raise
        
        # Update display manager settings
        self.display_manager.set_display_position(new_config.display_position)
        self.display_manager.set_display_timeout(new_config.display_timeout)
        
        # Update config (excluding api_key which is stored securely)
        self.config.llm_provider = new_config.llm_provider
        self.config.active_adapter = new_config.active_adapter
        self.config.display_position = new_config.display_position
        self.config.display_timeout = new_config.display_timeout
        
        # Save config to file
        try:
            self.config_manager.save_config(self.config)
            logger.info("Configuration saved to file")
        except ConfigError as e:
            logger.error(f"Failed to save configuration: {e}")
            raise
        
        # Load new adapter if changed
        if adapter_changed:
            try:
                self.load_adapter(new_config.active_adapter)
                logger.info(f"Switched to adapter: {new_config.active_adapter}")
            except Exception as e:
                logger.error(f"Failed to load adapter: {e}")
                raise
        
        # Restart monitoring if it was active
        if was_monitoring and (provider_changed or adapter_changed):
            logger.info("Restarting monitoring with new configuration")
            try:
                self.start_monitoring()
                if self.main_window:
                    self.main_window.set_monitoring_state(True)
                if self.system_tray:
                    self.system_tray.set_monitoring_state(True)
            except Exception as e:
                logger.error(f"Failed to restart monitoring: {e}")
                # Don't raise - let user fix configuration
        
        logger.info("Configuration update complete")
    
    def _tray_start_monitoring(self):
        """System tray callback for Start menu item."""
        logger.info("System tray: Start monitoring requested")
        try:
            self.start_monitoring()
            if self.main_window:
                self.main_window.set_monitoring_state(True)
            if self.system_tray:
                self.system_tray.set_monitoring_state(True)
        except Exception as e:
            logger.error(f"Failed to start monitoring from tray: {e}")
            # Show error in main window if available
            if self.main_window:
                self.root.after(0, lambda: self._show_error("Start Failed", str(e)))
    
    def _tray_stop_monitoring(self):
        """System tray callback for Stop menu item."""
        logger.info("System tray: Stop monitoring requested")
        try:
            self.stop_monitoring()
            if self.main_window:
                self.main_window.set_monitoring_state(False)
            if self.system_tray:
                self.system_tray.set_monitoring_state(False)
        except Exception as e:
            logger.error(f"Failed to stop monitoring from tray: {e}")
    
    def _tray_show_window(self):
        """System tray callback for Show Window menu item."""
        logger.info("System tray: Show window requested")
        if self.main_window:
            self.root.after(0, self.main_window.show)
            if self.system_tray:
                self.system_tray.set_window_visible(True)
    
    def _tray_hide_window(self):
        """System tray callback for Hide Window menu item."""
        logger.info("System tray: Hide window requested")
        if self.main_window:
            self.root.after(0, self.main_window.hide)
            if self.system_tray:
                self.system_tray.set_window_visible(False)
    
    def _tray_exit_application(self):
        """System tray callback for Exit menu item."""
        logger.info("System tray: Exit application requested")
        # Stop monitoring first
        if self.is_monitoring:
            self.stop_monitoring()
        # Shutdown and exit
        self.shutdown()
        if self.root:
            self.root.after(0, self.root.quit)
    
    def _show_error(self, title: str, message: str):
        """Show error dialog in main window."""
        from tkinter import messagebox
        messagebox.showerror(title, message)
    
    def start_monitoring(self) -> None:
        """
        Starts game state monitoring.
        
        Raises:
            RuntimeError: If no adapter is loaded or API key is not configured
        """
        if self.is_monitoring:
            logger.warning("Monitoring already active")
            return
        
        logger.info("Starting monitoring")
        
        # Validate prerequisites
        if self.current_adapter is None:
            error_msg = "No game adapter loaded. Please select a game first."
            logger.error(error_msg)
            self.error_handler.handle_error(
                AdapterError(error_msg),
                {"operation": "start_monitoring"}
            )
            raise RuntimeError(error_msg)
        
        # Get API key for configured provider
        try:
            api_key = self.config_manager.get_api_key(self.config.llm_provider)
            if not api_key:
                error_msg = f"No API key configured for {self.config.llm_provider}"
                logger.error(error_msg)
                self.error_handler.handle_error(
                    ConfigError(error_msg),
                    {"operation": "start_monitoring"}
                )
                raise RuntimeError(error_msg)
        except ConfigError as e:
            logger.error(f"Failed to retrieve API key: {e}")
            self.error_handler.handle_error(e, {"operation": "start_monitoring"})
            raise RuntimeError(f"Failed to retrieve API key: {e}")
        
        # Initialize LLM provider
        try:
            self.llm_provider = self._create_llm_provider(self.config.llm_provider)
            logger.info(f"LLM provider initialized: {self.config.llm_provider}")
        except Exception as e:
            error_msg = f"Failed to initialize LLM provider: {e}"
            logger.error(error_msg)
            raise RuntimeError(error_msg)
        
        # Initialize LLM analyzer
        self.llm_analyzer = LLMAnalyzer(
            provider=self.llm_provider,
            api_key=api_key,
            max_workers=4
        )
        
        # Set up callbacks for LLM analyzer
        self.llm_analyzer.set_completion_callback(self._on_recommendation_received)
        self.llm_analyzer.set_error_callback(self._on_analysis_error)
        
        # Initialize game monitor with current adapter
        self.game_monitor = GameMonitor(
            adapter=self.current_adapter,
            capturer=self.capturer,
            analyzer=self.llm_analyzer,
            poll_interval=self.config.poll_interval
        )
        
        # Start monitoring
        self.game_monitor.start()
        self.is_monitoring = True
        
        logger.info(f"Monitoring started for {self.current_adapter_name}")
    
    def stop_monitoring(self) -> None:
        """Stops game state monitoring and cleans up resources."""
        if not self.is_monitoring:
            logger.warning("Monitoring not active")
            return
        
        logger.info("Stopping monitoring")
        
        # Stop game monitor
        if self.game_monitor:
            self.game_monitor.stop()
            self.game_monitor = None
        
        # Shutdown LLM analyzer
        if self.llm_analyzer:
            self.llm_analyzer.shutdown(wait=False)
            self.llm_analyzer = None
        
        # Clear any displayed recommendations
        self.display_manager.clear_recommendation()
        
        self.is_monitoring = False
        logger.info("Monitoring stopped")
    
    def load_adapter(self, game_name: str) -> None:
        """
        Loads a game adapter by name.
        
        Args:
            game_name: Name of the game adapter to load
            
        Raises:
            ValueError: If adapter not found
        """
        logger.info(f"Loading adapter: {game_name}")
        
        # Get adapter class from loader
        adapter_class = self.adapter_loader.get_adapter(game_name)
        
        if adapter_class is None:
            error_msg = f"Adapter not found: {game_name}"
            logger.error(error_msg)
            raise ValueError(error_msg)
        
        # Stop monitoring if active
        was_monitoring = self.is_monitoring
        if was_monitoring:
            logger.info("Stopping monitoring to switch adapter")
            self.stop_monitoring()
        
        # Instantiate adapter
        try:
            self.current_adapter = adapter_class()
            self.current_adapter_name = game_name
            logger.info(f"Adapter loaded: {self.current_adapter.get_game_name()}")
        except Exception as e:
            error_msg = f"Failed to instantiate adapter {game_name}: {e}"
            logger.error(error_msg)
            self.error_handler.handle_error(
                AdapterError(error_msg),
                {"operation": "load_adapter", "adapter_name": game_name}
            )
            raise ValueError(error_msg)
        
        # Update config
        self.config.active_adapter = game_name
        try:
            self.config_manager.save_config(self.config)
            logger.debug("Configuration saved with new adapter")
        except ConfigError as e:
            logger.warning(f"Failed to save config: {e}")
        
        # Update UI if available
        if self.main_window:
            self.main_window.set_active_game(game_name)
        
        # Restart monitoring if it was active
        if was_monitoring:
            logger.info("Restarting monitoring with new adapter")
            self.start_monitoring()
    
    def get_available_adapters(self) -> List[str]:
        """
        Gets list of available game adapter names.
        
        Returns:
            List of game names for which adapters are available
        """
        return self.adapter_loader.get_available_adapters()
    
    def reload_adapters(self) -> None:
        """
        Reloads all adapters from plugins directory.
        Useful for picking up newly added adapters without restarting.
        """
        logger.info("Reloading adapters")
        
        try:
            self.available_adapters = self.adapter_loader.reload_adapters()
            logger.info(f"Reloaded {len(self.available_adapters)} adapter(s)")
        except Exception as e:
            logger.error(f"Failed to reload adapters: {e}")
            self.error_handler.handle_error(
                AdapterError(f"Failed to reload adapters: {e}"),
                {"operation": "reload_adapters"}
            )
    
    def get_current_adapter_name(self) -> Optional[str]:
        """
        Gets the name of the currently loaded adapter.
        
        Returns:
            Name of current adapter, or None if no adapter loaded
        """
        return self.current_adapter_name
    
    def set_llm_provider(self, provider_name: str, api_key: str) -> None:
        """
        Sets the LLM provider and API key.
        
        Args:
            provider_name: Name of LLM provider ('openai', 'claude', 'gemini')
            api_key: API key for the provider
            
        Raises:
            ValueError: If provider name is invalid
        """
        logger.info(f"Setting LLM provider: {provider_name}")
        
        # Validate provider name
        valid_providers = ['openai', 'claude', 'gemini']
        if provider_name not in valid_providers:
            error_msg = f"Invalid provider: {provider_name}. Must be one of {valid_providers}"
            logger.error(error_msg)
            raise ValueError(error_msg)
        
        # Stop monitoring if active
        was_monitoring = self.is_monitoring
        if was_monitoring:
            logger.info("Stopping monitoring to change provider")
            self.stop_monitoring()
        
        # Update config
        self.config.llm_provider = provider_name
        
        # Store API key securely
        try:
            self.config_manager.set_api_key(provider_name, api_key)
            logger.info(f"API key stored for {provider_name}")
        except ConfigError as e:
            logger.error(f"Failed to store API key: {e}")
            raise ValueError(f"Failed to store API key: {e}")
        
        # Save config
        try:
            self.config_manager.save_config(self.config)
            logger.debug("Configuration saved with new provider")
        except ConfigError as e:
            logger.warning(f"Failed to save config: {e}")
        
        # Restart monitoring if it was active
        if was_monitoring:
            logger.info("Restarting monitoring with new provider")
            self.start_monitoring()
    
    def _create_llm_provider(self, provider_name: str) -> LLMProvider:
        """
        Creates an LLM provider instance.
        
        Args:
            provider_name: Name of the provider ('openai', 'claude', 'gemini')
            
        Returns:
            LLMProvider instance
            
        Raises:
            ValueError: If provider name is invalid
        """
        if provider_name == 'openai':
            return OpenAIProvider()
        elif provider_name == 'claude':
            return ClaudeProvider()
        elif provider_name == 'gemini':
            return GeminiProvider()
        else:
            raise ValueError(f"Unknown provider: {provider_name}")
    
    def _on_recommendation_received(self, recommendation: str) -> None:
        """
        Callback when LLM analysis completes successfully.
        
        Args:
            recommendation: Formatted recommendation text
        """
        logger.info(f"Recommendation received: {recommendation}")
        self.display_manager.show_recommendation(recommendation)
    
    def _on_analysis_error(self, error: Exception) -> None:
        """
        Callback when LLM analysis fails.
        
        Args:
            error: The exception that occurred
        """
        logger.error(f"Analysis error: {error}")
        self.error_handler.handle_error(
            error,
            {"operation": "llm_analysis", "retry_count": 2}  # Already retried in analyzer
        )
    
    def shutdown(self) -> None:
        """Cleanup all resources."""
        logger.info("Shutting down CardGameHelper")
        
        # Stop monitoring
        if self.is_monitoring:
            self.stop_monitoring()
        
        # Stop system tray
        if self.system_tray:
            self.system_tray.stop()
            self.system_tray = None
        
        # Cleanup display manager
        self.display_manager.destroy()
        
        logger.info("CardGameHelper shutdown complete")
