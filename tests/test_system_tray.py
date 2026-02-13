"""Tests for system tray functionality."""

import pytest
from unittest.mock import Mock, patch, MagicMock
from src.system_tray import SystemTray


class TestSystemTray:
    """Test suite for SystemTray class."""
    
    def test_system_tray_initialization(self):
        """Test that system tray can be initialized."""
        tray = SystemTray()
        
        assert tray is not None
        assert tray.icon is None  # Not started yet
        assert tray.on_start_callback is None
        assert tray.on_stop_callback is None
        assert tray.on_show_callback is None
        assert tray.on_hide_callback is None
        assert tray.on_exit_callback is None
    
    def test_set_callbacks(self):
        """Test setting callbacks for tray menu items."""
        tray = SystemTray()
        
        start_callback = Mock()
        stop_callback = Mock()
        show_callback = Mock()
        hide_callback = Mock()
        exit_callback = Mock()
        
        tray.set_start_callback(start_callback)
        tray.set_stop_callback(stop_callback)
        tray.set_show_callback(show_callback)
        tray.set_hide_callback(hide_callback)
        tray.set_exit_callback(exit_callback)
        
        assert tray.on_start_callback == start_callback
        assert tray.on_stop_callback == stop_callback
        assert tray.on_show_callback == show_callback
        assert tray.on_hide_callback == hide_callback
        assert tray.on_exit_callback == exit_callback
    
    def test_monitoring_state_update(self):
        """Test updating monitoring state."""
        tray = SystemTray()
        
        # Initially not monitoring
        assert tray._is_monitoring is False
        
        # Set to monitoring
        tray.set_monitoring_state(True)
        assert tray._is_monitoring is True
        
        # Set to not monitoring
        tray.set_monitoring_state(False)
        assert tray._is_monitoring is False
    
    def test_window_visibility_state_update(self):
        """Test updating window visibility state."""
        tray = SystemTray()
        
        # Initially visible
        assert tray._is_window_visible is True
        
        # Set to hidden
        tray.set_window_visible(False)
        assert tray._is_window_visible is False
        
        # Set to visible
        tray.set_window_visible(True)
        assert tray._is_window_visible is True
    
    def test_create_icon_image(self):
        """Test icon image creation."""
        tray = SystemTray()
        
        image = tray._create_icon_image()
        
        assert image is not None
        assert image.size == (64, 64)
        assert image.mode == 'RGB'
    
    def test_create_menu(self):
        """Test menu creation."""
        tray = SystemTray()
        
        menu = tray._create_menu()
        
        assert menu is not None
        # Menu should have items (Start, Stop, Show, Hide, Exit)
        # We can't easily test the menu structure without starting the tray
    
    @patch('src.system_tray.pystray.Icon')
    def test_start_tray(self, mock_icon_class):
        """Test starting the system tray."""
        tray = SystemTray()
        mock_icon = MagicMock()
        mock_icon_class.return_value = mock_icon
        
        tray.start()
        
        # Verify icon was created
        mock_icon_class.assert_called_once()
        assert tray.icon == mock_icon
        assert tray.tray_thread is not None
    
    def test_start_tray_already_running(self):
        """Test starting tray when already running."""
        tray = SystemTray()
        tray.icon = MagicMock()  # Simulate already running
        
        # Should not raise error, just log warning
        tray.start()
    
    @patch('src.system_tray.pystray.Icon')
    def test_stop_tray(self, mock_icon_class):
        """Test stopping the system tray."""
        tray = SystemTray()
        mock_icon = MagicMock()
        tray.icon = mock_icon
        
        tray.stop()
        
        # Verify icon was stopped
        mock_icon.stop.assert_called_once()
        assert tray.icon is None
    
    def test_stop_tray_not_running(self):
        """Test stopping tray when not running."""
        tray = SystemTray()
        
        # Should not raise error, just log warning
        tray.stop()
    
    def test_start_callback_invoked(self):
        """Test that start callback is invoked."""
        tray = SystemTray()
        start_callback = Mock()
        tray.set_start_callback(start_callback)
        
        # Simulate menu item click
        tray._on_start_clicked(None, None)
        
        start_callback.assert_called_once()
    
    def test_stop_callback_invoked(self):
        """Test that stop callback is invoked."""
        tray = SystemTray()
        stop_callback = Mock()
        tray.set_stop_callback(stop_callback)
        
        # Simulate menu item click
        tray._on_stop_clicked(None, None)
        
        stop_callback.assert_called_once()
    
    def test_show_callback_invoked(self):
        """Test that show callback is invoked."""
        tray = SystemTray()
        show_callback = Mock()
        tray.set_show_callback(show_callback)
        
        # Simulate menu item click
        tray._on_show_clicked(None, None)
        
        show_callback.assert_called_once()
        assert tray._is_window_visible is True
    
    def test_hide_callback_invoked(self):
        """Test that hide callback is invoked."""
        tray = SystemTray()
        hide_callback = Mock()
        tray.set_hide_callback(hide_callback)
        
        # Simulate menu item click
        tray._on_hide_clicked(None, None)
        
        hide_callback.assert_called_once()
        assert tray._is_window_visible is False
    
    def test_exit_callback_invoked(self):
        """Test that exit callback is invoked."""
        tray = SystemTray()
        exit_callback = Mock()
        tray.set_exit_callback(exit_callback)
        tray.icon = MagicMock()  # Mock icon to avoid errors
        
        # Simulate menu item click
        tray._on_exit_clicked(None, None)
        
        exit_callback.assert_called_once()
    
    def test_callback_error_handling(self):
        """Test that callback errors are handled gracefully."""
        tray = SystemTray()
        
        # Set callback that raises error
        def error_callback():
            raise Exception("Test error")
        
        tray.set_start_callback(error_callback)
        
        # Should not raise, just log error
        tray._on_start_clicked(None, None)
