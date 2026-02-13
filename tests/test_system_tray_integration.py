"""Integration tests for system tray with CardGameHelper."""

import pytest
from unittest.mock import Mock, patch, MagicMock
import tkinter as tk
from src.card_game_helper import CardGameHelper


class TestSystemTrayIntegration:
    """Test suite for system tray integration with CardGameHelper."""
    
    @patch('src.card_game_helper.SystemTray')
    @patch('src.card_game_helper.tk.Tk')
    def test_system_tray_created_on_ui_setup(self, mock_tk, mock_tray_class):
        """Test that system tray is created when UI is set up."""
        # Setup mocks
        mock_root = MagicMock()
        mock_tk.return_value = mock_root
        mock_tray = MagicMock()
        mock_tray_class.return_value = mock_tray
        
        # Create app and setup UI
        app = CardGameHelper()
        app.setup_ui()
        
        # Verify system tray was created and started
        mock_tray_class.assert_called_once()
        assert app.system_tray == mock_tray
        mock_tray.start.assert_called_once()
    
    @patch('src.card_game_helper.SystemTray')
    @patch('src.card_game_helper.tk.Tk')
    def test_system_tray_callbacks_set(self, mock_tk, mock_tray_class):
        """Test that system tray callbacks are properly set."""
        # Setup mocks
        mock_root = MagicMock()
        mock_tk.return_value = mock_root
        mock_tray = MagicMock()
        mock_tray_class.return_value = mock_tray
        
        # Create app and setup UI
        app = CardGameHelper()
        app.setup_ui()
        
        # Verify all callbacks were set
        mock_tray.set_start_callback.assert_called_once()
        mock_tray.set_stop_callback.assert_called_once()
        mock_tray.set_show_callback.assert_called_once()
        mock_tray.set_hide_callback.assert_called_once()
        mock_tray.set_exit_callback.assert_called_once()
    
    @patch('src.card_game_helper.SystemTray')
    @patch('src.card_game_helper.tk.Tk')
    def test_tray_start_updates_both_ui_and_tray(self, mock_tk, mock_tray_class):
        """Test that starting from tray updates both UI and tray state."""
        # Setup mocks
        mock_root = MagicMock()
        mock_tk.return_value = mock_root
        mock_tray = MagicMock()
        mock_tray_class.return_value = mock_tray
        
        # Create app and setup UI
        app = CardGameHelper()
        
        # Mock the adapter and config
        app.current_adapter = MagicMock()
        app.current_adapter_name = "Test Game"
        app.config_manager.get_api_key = MagicMock(return_value="test-key")
        
        app.setup_ui()
        
        # Get the start callback that was set
        start_callback = mock_tray.set_start_callback.call_args[0][0]
        
        # Mock monitoring components
        with patch.object(app, 'start_monitoring'):
            # Call the start callback
            start_callback()
            
            # Verify start_monitoring was called
            app.start_monitoring.assert_called_once()
    
    @patch('src.card_game_helper.SystemTray')
    @patch('src.card_game_helper.tk.Tk')
    def test_tray_stop_updates_both_ui_and_tray(self, mock_tk, mock_tray_class):
        """Test that stopping from tray updates both UI and tray state."""
        # Setup mocks
        mock_root = MagicMock()
        mock_tk.return_value = mock_root
        mock_tray = MagicMock()
        mock_tray_class.return_value = mock_tray
        
        # Create app and setup UI
        app = CardGameHelper()
        app.setup_ui()
        
        # Get the stop callback that was set
        stop_callback = mock_tray.set_stop_callback.call_args[0][0]
        
        # Mock monitoring components
        with patch.object(app, 'stop_monitoring'):
            # Call the stop callback
            stop_callback()
            
            # Verify stop_monitoring was called
            app.stop_monitoring.assert_called_once()
    
    @patch('src.card_game_helper.SystemTray')
    @patch('src.card_game_helper.tk.Tk')
    def test_tray_show_window_callback(self, mock_tk, mock_tray_class):
        """Test that show window callback works correctly."""
        # Setup mocks
        mock_root = MagicMock()
        mock_tk.return_value = mock_root
        mock_tray = MagicMock()
        mock_tray_class.return_value = mock_tray
        
        # Create app and setup UI
        app = CardGameHelper()
        app.setup_ui()
        
        # Get the show callback that was set
        show_callback = mock_tray.set_show_callback.call_args[0][0]
        
        # Call the show callback
        show_callback()
        
        # Verify window show was scheduled
        mock_root.after.assert_called()
    
    @patch('src.card_game_helper.SystemTray')
    @patch('src.card_game_helper.tk.Tk')
    def test_tray_hide_window_callback(self, mock_tk, mock_tray_class):
        """Test that hide window callback works correctly."""
        # Setup mocks
        mock_root = MagicMock()
        mock_tk.return_value = mock_root
        mock_tray = MagicMock()
        mock_tray_class.return_value = mock_tray
        
        # Create app and setup UI
        app = CardGameHelper()
        app.setup_ui()
        
        # Get the hide callback that was set
        hide_callback = mock_tray.set_hide_callback.call_args[0][0]
        
        # Call the hide callback
        hide_callback()
        
        # Verify window hide was scheduled
        mock_root.after.assert_called()
    
    @patch('src.card_game_helper.SystemTray')
    @patch('src.card_game_helper.tk.Tk')
    def test_tray_exit_callback(self, mock_tk, mock_tray_class):
        """Test that exit callback shuts down properly."""
        # Setup mocks
        mock_root = MagicMock()
        mock_tk.return_value = mock_root
        mock_tray = MagicMock()
        mock_tray_class.return_value = mock_tray
        
        # Create app and setup UI
        app = CardGameHelper()
        app.setup_ui()
        
        # Get the exit callback that was set
        exit_callback = mock_tray.set_exit_callback.call_args[0][0]
        
        # Mock shutdown
        with patch.object(app, 'shutdown'):
            # Call the exit callback
            exit_callback()
            
            # Verify shutdown was called
            app.shutdown.assert_called_once()
    
    @patch('src.card_game_helper.SystemTray')
    @patch('src.card_game_helper.tk.Tk')
    def test_window_close_updates_tray_state(self, mock_tk, mock_tray_class):
        """Test that closing window updates tray visibility state."""
        # Setup mocks
        mock_root = MagicMock()
        mock_tk.return_value = mock_root
        mock_tray = MagicMock()
        mock_tray_class.return_value = mock_tray
        
        # Create app and setup UI
        app = CardGameHelper()
        app.setup_ui()
        
        # Simulate window close
        app._ui_window_closed()
        
        # Verify tray was updated
        mock_tray.set_window_visible.assert_called_with(False)
    
    @patch('src.card_game_helper.SystemTray')
    @patch('src.card_game_helper.tk.Tk')
    def test_system_tray_stopped_on_shutdown(self, mock_tk, mock_tray_class):
        """Test that system tray is stopped during shutdown."""
        # Setup mocks
        mock_root = MagicMock()
        mock_tk.return_value = mock_root
        mock_tray = MagicMock()
        mock_tray_class.return_value = mock_tray
        
        # Create app and setup UI
        app = CardGameHelper()
        app.setup_ui()
        
        # Shutdown
        app.shutdown()
        
        # Verify tray was stopped
        mock_tray.stop.assert_called_once()
        assert app.system_tray is None
    
    @patch('src.card_game_helper.SystemTray')
    @patch('src.card_game_helper.tk.Tk')
    def test_tray_state_synced_with_monitoring(self, mock_tk, mock_tray_class):
        """Test that tray monitoring state is synced when starting/stopping."""
        # Setup mocks
        mock_root = MagicMock()
        mock_tk.return_value = mock_root
        mock_tray = MagicMock()
        mock_tray_class.return_value = mock_tray
        
        # Create app and setup UI
        app = CardGameHelper()
        
        # Mock the adapter and config
        app.current_adapter = MagicMock()
        app.current_adapter_name = "Test Game"
        app.config_manager.get_api_key = MagicMock(return_value="test-key")
        
        app.setup_ui()
        
        # Mock monitoring components
        app.game_monitor = MagicMock()
        app.llm_analyzer = MagicMock()
        
        # Start monitoring via UI
        app._ui_start_monitoring()
        
        # Verify tray state was updated
        mock_tray.set_monitoring_state.assert_called_with(True)
        
        # Stop monitoring via UI
        app._ui_stop_monitoring()
        
        # Verify tray state was updated
        mock_tray.set_monitoring_state.assert_called_with(False)
