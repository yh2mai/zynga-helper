"""Unit tests for MainWindow UI component."""

import pytest
import tkinter as tk
from unittest.mock import Mock, patch
from src.main_window import MainWindow


@pytest.fixture
def root():
    """Create a Tk root window for testing."""
    root = tk.Tk()
    yield root
    try:
        root.destroy()
    except:
        pass


@pytest.fixture
def main_window(root):
    """Create a MainWindow instance for testing."""
    window = MainWindow(root)
    yield window
    try:
        window.destroy()
    except:
        pass


class TestMainWindowComponents:
    """Test that all required UI components exist."""
    
    def test_start_button_exists(self, main_window):
        """Verify Start button is present in UI."""
        assert main_window.start_button is not None
        assert main_window.start_button.cget("text") == "Start"
    
    def test_stop_button_exists(self, main_window):
        """Verify Stop button is present in UI."""
        assert main_window.stop_button is not None
        assert main_window.stop_button.cget("text") == "Stop"
    
    def test_status_label_exists(self, main_window):
        """Verify status indicator label is present."""
        assert main_window.status_label is not None
        # Initial state should be "Stopped"
        assert main_window.status_label.cget("text") == "Stopped"
    
    def test_game_label_exists(self, main_window):
        """Verify game information label is present."""
        assert main_window.game_label is not None


class TestButtonClickHandlers:
    """Test button click handlers."""
    
    def test_start_button_click_handler(self, main_window):
        """Verify Start button click handler is implemented."""
        # Set up mock callback
        mock_callback = Mock()
        main_window.set_start_callback(mock_callback)
        
        # Simulate button click
        main_window.start_button.invoke()
        
        # Verify callback was called
        mock_callback.assert_called_once()
    
    def test_stop_button_click_handler(self, main_window):
        """Verify Stop button click handler is implemented."""
        # Set up mock callback
        mock_callback = Mock()
        main_window.set_stop_callback(mock_callback)
        
        # Enable stop button first
        main_window.stop_button.config(state="normal")
        
        # Simulate button click
        main_window.stop_button.invoke()
        
        # Verify callback was called
        mock_callback.assert_called_once()
    
    def test_start_callback_error_handling(self, main_window):
        """Verify error handling in start callback."""
        # Set up callback that raises exception
        def failing_callback():
            raise RuntimeError("Test error")
        
        main_window.set_start_callback(failing_callback)
        
        # Mock messagebox to prevent actual dialog
        with patch('src.main_window.messagebox.showerror') as mock_error:
            # Simulate button click
            main_window.start_button.invoke()
            
            # Verify error dialog was shown
            mock_error.assert_called_once()
    
    def test_stop_callback_error_handling(self, main_window):
        """Verify error handling in stop callback."""
        # Set up callback that raises exception
        def failing_callback():
            raise RuntimeError("Test error")
        
        main_window.set_stop_callback(failing_callback)
        main_window.stop_button.config(state="normal")
        
        # Mock messagebox to prevent actual dialog
        with patch('src.main_window.messagebox.showerror') as mock_error:
            # Simulate button click
            main_window.stop_button.invoke()
            
            # Verify error dialog was shown
            mock_error.assert_called_once()


class TestWindowCloseHandler:
    """Test window close handler (minimize to tray)."""
    
    def test_window_close_handler_exists(self, main_window):
        """Verify window close handler is implemented."""
        # The protocol should be set
        close_handler = main_window.root.protocol("WM_DELETE_WINDOW")
        assert close_handler is not None
    
    def test_window_close_minimizes_to_tray(self, main_window):
        """Verify window close minimizes to tray instead of exiting."""
        # Set up mock callback
        mock_callback = Mock()
        main_window.set_close_callback(mock_callback)
        
        # Simulate window close
        main_window._on_window_close()
        
        # Verify callback was called
        mock_callback.assert_called_once()
        
        # Verify window is withdrawn (hidden), not destroyed
        assert main_window.root.state() == "withdrawn"
    
    def test_window_close_callback_error_handling(self, main_window):
        """Verify error handling in close callback."""
        # Set up callback that raises exception
        def failing_callback():
            raise RuntimeError("Test error")
        
        main_window.set_close_callback(failing_callback)
        
        # Simulate window close - should not raise exception
        main_window._on_window_close()
        
        # Window should still be withdrawn despite error
        assert main_window.root.state() == "withdrawn"


class TestUIStateConsistency:
    """Test UI state consistency based on monitoring state."""
    
    def test_initial_state_stopped(self, main_window):
        """Verify initial UI state is stopped."""
        # Status should show "Stopped"
        assert main_window.status_label.cget("text") == "Stopped"
        
        # Start button should be enabled
        assert main_window.start_button.cget("state") == "normal"
        
        # Stop button should be disabled
        assert main_window.stop_button.cget("state") == "disabled"
    
    def test_state_when_monitoring_active(self, main_window):
        """Verify UI state when monitoring is active."""
        # Set monitoring state to active
        main_window.set_monitoring_state(True)
        
        # Status should show "Running"
        assert main_window.status_label.cget("text") == "Running"
        
        # Start button should be disabled
        assert main_window.start_button.cget("state") == "disabled"
        
        # Stop button should be enabled
        assert main_window.stop_button.cget("state") == "normal"
    
    def test_state_when_monitoring_stopped(self, main_window):
        """Verify UI state when monitoring is stopped."""
        # First set to active
        main_window.set_monitoring_state(True)
        
        # Then set to stopped
        main_window.set_monitoring_state(False)
        
        # Status should show "Stopped"
        assert main_window.status_label.cget("text") == "Stopped"
        
        # Start button should be enabled
        assert main_window.start_button.cget("state") == "normal"
        
        # Stop button should be disabled
        assert main_window.stop_button.cget("state") == "disabled"
    
    def test_status_indicator_color_when_running(self, main_window):
        """Verify status indicator shows correct color when running."""
        main_window.set_monitoring_state(True)
        
        # Should have green color scheme
        fg_color = main_window.status_label.cget("fg")
        assert fg_color == "#27ae60"  # Green
    
    def test_status_indicator_color_when_stopped(self, main_window):
        """Verify status indicator shows correct color when stopped."""
        main_window.set_monitoring_state(False)
        
        # Should have red color scheme
        fg_color = main_window.status_label.cget("fg")
        assert fg_color == "#e74c3c"  # Red


class TestActiveGameDisplay:
    """Test active game display functionality."""
    
    def test_set_active_game(self, main_window):
        """Verify active game can be set and displayed."""
        game_name = "Zynga Poker"
        main_window.set_active_game(game_name)
        
        # Game label should show the active game
        label_text = main_window.game_label.cget("text")
        assert game_name in label_text
    
    def test_clear_active_game(self, main_window):
        """Verify active game can be cleared."""
        # First set a game
        main_window.set_active_game("Zynga Poker")
        
        # Then clear it
        main_window.set_active_game(None)
        
        # Should show "No game selected"
        label_text = main_window.game_label.cget("text")
        assert "No game selected" in label_text
    
    def test_initial_game_state(self, main_window):
        """Verify initial game state shows no game selected."""
        label_text = main_window.game_label.cget("text")
        assert "No game selected" in label_text


class TestWindowVisibility:
    """Test window show/hide functionality."""
    
    def test_show_window(self, main_window):
        """Verify window can be shown."""
        # First hide it
        main_window.hide()
        
        # Then show it
        main_window.show()
        
        # Window should be visible
        assert main_window.root.state() != "withdrawn"
    
    def test_hide_window(self, main_window):
        """Verify window can be hidden."""
        main_window.hide()
        
        # Window should be withdrawn
        assert main_window.root.state() == "withdrawn"


class TestCallbackSetters:
    """Test callback setter methods."""
    
    def test_set_start_callback(self, main_window):
        """Verify start callback can be set."""
        mock_callback = Mock()
        main_window.set_start_callback(mock_callback)
        
        assert main_window.on_start_callback == mock_callback
    
    def test_set_stop_callback(self, main_window):
        """Verify stop callback can be set."""
        mock_callback = Mock()
        main_window.set_stop_callback(mock_callback)
        
        assert main_window.on_stop_callback == mock_callback
    
    def test_set_close_callback(self, main_window):
        """Verify close callback can be set."""
        mock_callback = Mock()
        main_window.set_close_callback(mock_callback)
        
        assert main_window.on_close_callback == mock_callback
