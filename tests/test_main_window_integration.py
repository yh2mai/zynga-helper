"""Integration tests for MainWindow with CardGameHelper."""

import pytest
import tkinter as tk
from unittest.mock import Mock, patch, MagicMock
from src.card_game_helper import CardGameHelper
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
def app_with_ui(root):
    """Create a CardGameHelper with UI for testing."""
    with patch('src.card_game_helper.AdapterLoader'):
        app = CardGameHelper()
        app.setup_ui(root)
        yield app
        try:
            app.shutdown()
        except:
            pass


class TestMainWindowIntegration:
    """Test MainWindow integration with CardGameHelper."""
    
    def test_ui_setup_creates_main_window(self, root):
        """Verify setup_ui creates MainWindow instance."""
        with patch('src.card_game_helper.AdapterLoader'):
            app = CardGameHelper()
            main_window = app.setup_ui(root)
            
            assert main_window is not None
            assert isinstance(main_window, MainWindow)
            assert app.main_window == main_window
    
    def test_ui_callbacks_wired_correctly(self, app_with_ui):
        """Verify UI callbacks are wired to CardGameHelper methods."""
        # Check that callbacks are set
        assert app_with_ui.main_window.on_start_callback is not None
        assert app_with_ui.main_window.on_stop_callback is not None
        assert app_with_ui.main_window.on_close_callback is not None
    
    def test_start_button_updates_monitoring_state(self, app_with_ui):
        """Verify Start button updates monitoring state in UI."""
        # Mock the start_monitoring to avoid actual monitoring
        with patch.object(app_with_ui, 'start_monitoring'):
            # Initial state should be stopped
            assert app_with_ui.main_window.status_label.cget("text") == "Stopped"
            
            # Click start button
            app_with_ui.main_window.start_button.invoke()
            
            # UI should update to running
            assert app_with_ui.main_window.status_label.cget("text") == "Running"
    
    def test_stop_button_updates_monitoring_state(self, app_with_ui):
        """Verify Stop button updates monitoring state in UI."""
        # Mock the methods to avoid actual monitoring
        with patch.object(app_with_ui, 'start_monitoring'), \
             patch.object(app_with_ui, 'stop_monitoring'):
            
            # Start monitoring first
            app_with_ui.main_window.start_button.invoke()
            assert app_with_ui.main_window.status_label.cget("text") == "Running"
            
            # Click stop button
            app_with_ui.main_window.stop_button.invoke()
            
            # UI should update to stopped
            assert app_with_ui.main_window.status_label.cget("text") == "Stopped"
    
    def test_load_adapter_updates_ui(self, app_with_ui):
        """Verify loading an adapter updates the UI game display."""
        # Mock adapter
        mock_adapter_class = Mock()
        mock_adapter_instance = Mock()
        mock_adapter_instance.get_game_name.return_value = "Test Game"
        mock_adapter_class.return_value = mock_adapter_instance
        
        # Mock adapter loader
        app_with_ui.adapter_loader.get_adapter = Mock(return_value=mock_adapter_class)
        
        # Load adapter
        app_with_ui.load_adapter("Test Game")
        
        # Verify UI updated
        game_text = app_with_ui.main_window.game_label.cget("text")
        assert "Test Game" in game_text
    
    def test_window_close_hides_window(self, app_with_ui):
        """Verify window close hides the window (minimize to tray)."""
        # Trigger window close
        app_with_ui.main_window._on_window_close()
        
        # Window should be withdrawn
        assert app_with_ui.root.state() == "withdrawn"
    
    def test_ui_state_consistency_on_start(self, app_with_ui):
        """Verify UI state consistency when starting monitoring."""
        with patch.object(app_with_ui, 'start_monitoring'):
            # Initial state
            assert app_with_ui.main_window.start_button.cget("state") == "normal"
            assert app_with_ui.main_window.stop_button.cget("state") == "disabled"
            
            # Start monitoring
            app_with_ui.main_window.start_button.invoke()
            
            # Buttons should swap states
            assert app_with_ui.main_window.start_button.cget("state") == "disabled"
            assert app_with_ui.main_window.stop_button.cget("state") == "normal"
    
    def test_ui_state_consistency_on_stop(self, app_with_ui):
        """Verify UI state consistency when stopping monitoring."""
        with patch.object(app_with_ui, 'start_monitoring'), \
             patch.object(app_with_ui, 'stop_monitoring'):
            
            # Start first
            app_with_ui.main_window.start_button.invoke()
            
            # Stop monitoring
            app_with_ui.main_window.stop_button.invoke()
            
            # Buttons should swap back
            assert app_with_ui.main_window.start_button.cget("state") == "normal"
            assert app_with_ui.main_window.stop_button.cget("state") == "disabled"
    
    def test_ui_shows_active_game_on_startup(self, root):
        """Verify UI shows active game when adapter is loaded on startup."""
        with patch('src.card_game_helper.AdapterLoader'):
            # Create app with mock adapter
            app = CardGameHelper()
            
            # Mock adapter
            mock_adapter_class = Mock()
            mock_adapter_instance = Mock()
            mock_adapter_instance.get_game_name.return_value = "Startup Game"
            mock_adapter_class.return_value = mock_adapter_instance
            
            app.adapter_loader.get_adapter = Mock(return_value=mock_adapter_class)
            app.load_adapter("Startup Game")
            
            # Setup UI after loading adapter
            main_window = app.setup_ui(root)
            
            # UI should show the active game
            game_text = main_window.game_label.cget("text")
            assert "Startup Game" in game_text


class TestUIErrorHandling:
    """Test error handling in UI integration."""
    
    def test_start_monitoring_error_shows_in_ui(self, app_with_ui):
        """Verify errors during start monitoring are shown to user."""
        # Mock start_monitoring to raise an error
        with patch.object(app_with_ui, 'start_monitoring', side_effect=RuntimeError("Test error")), \
             patch('src.main_window.messagebox.showerror') as mock_error:
            
            # Click start button
            app_with_ui.main_window.start_button.invoke()
            
            # Error dialog should be shown
            mock_error.assert_called_once()
            
            # UI should remain in stopped state
            assert app_with_ui.main_window.status_label.cget("text") == "Stopped"
    
    def test_stop_monitoring_error_shows_in_ui(self, app_with_ui):
        """Verify errors during stop monitoring are shown to user."""
        with patch.object(app_with_ui, 'start_monitoring'), \
             patch.object(app_with_ui, 'stop_monitoring', side_effect=RuntimeError("Test error")), \
             patch('src.main_window.messagebox.showerror') as mock_error:
            
            # Start first
            app_with_ui.main_window.start_button.invoke()
            
            # Click stop button
            app_with_ui.main_window.stop_button.invoke()
            
            # Error dialog should be shown
            mock_error.assert_called_once()
