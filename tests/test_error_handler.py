"""Tests for ErrorHandler component."""

import pytest
import logging
from unittest.mock import Mock, MagicMock, patch
from src.error_handler import (
    ErrorHandler,
    GameDetectionError,
    AdapterError
)
from src.llm_provider import APIError
from src.config_manager import ConfigError
from src.credential_manager import CredentialError
from src.screenshot_capturer import CaptureError, InvalidResolutionError


class TestErrorHandler:
    """Test suite for ErrorHandler class."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.display_manager = Mock()
        self.error_handler = ErrorHandler(
            display_manager=self.display_manager,
            max_retries=2,
            base_backoff=0.01  # Short backoff for tests
        )
    
    def test_initialization(self):
        """Test ErrorHandler initialization."""
        handler = ErrorHandler(
            display_manager=self.display_manager,
            max_retries=3,
            base_backoff=2.0
        )
        
        assert handler.display_manager == self.display_manager
        assert handler.max_retries == 3
        assert handler.base_backoff == 2.0
        assert handler._default_behaviors == {}
    
    def test_handle_api_error_with_retries_available(self):
        """Test API error handling when retries are available."""
        error = APIError("Connection timeout")
        context = {"retry_count": 0, "operation": "LLM request"}
        
        self.error_handler._handle_api_error(error, context)
        
        # Should not show error to user yet (retries available)
        self.display_manager.show_error.assert_not_called()
    
    def test_handle_api_error_retries_exhausted(self):
        """Test API error handling when all retries are exhausted."""
        error = APIError("Connection timeout")
        context = {"retry_count": 2, "operation": "LLM request"}
        
        self.error_handler._handle_api_error(error, context)
        
        # Should show error to user
        self.display_manager.show_error.assert_called_once()
        assert "API unavailable" in self.display_manager.show_error.call_args[0][0]
    
    def test_handle_detection_error(self):
        """Test game detection error handling."""
        error = GameDetectionError("Game window not found")
        context = {"operation": "window detection"}
        
        self.error_handler._handle_detection_error(error, context)
        
        # Should show warning to user
        self.display_manager.show_warning.assert_called_once()
        assert "Game not detected" in self.display_manager.show_warning.call_args[0][0]
    
    def test_handle_adapter_error(self):
        """Test adapter error handling."""
        error = AdapterError("Method not implemented")
        context = {
            "adapter_name": "TestAdapter",
            "method_name": "detect_turn_event"
        }
        
        self.error_handler._handle_adapter_error(error, context)
        
        # Should show warning to user
        self.display_manager.show_warning.assert_called_once()
        assert "Adapter error" in self.display_manager.show_warning.call_args[0][0]
    
    def test_handle_capture_error_invalid_resolution(self):
        """Test handling of invalid resolution capture errors."""
        error = InvalidResolutionError("Resolution too low")
        context = {"operation": "screenshot capture"}
        
        self.error_handler._handle_capture_error(error, context)
        
        # Should show warning about resolution
        self.display_manager.show_warning.assert_called_once()
        assert "quality too low" in self.display_manager.show_warning.call_args[0][0]
    
    def test_handle_capture_error_general(self):
        """Test handling of general capture errors."""
        error = CaptureError("Window not accessible")
        context = {"operation": "screenshot capture"}
        
        self.error_handler._handle_capture_error(error, context)
        
        # Should show warning about capture failure
        self.display_manager.show_warning.assert_called_once()
        assert "capture failed" in self.display_manager.show_warning.call_args[0][0]
    
    def test_handle_config_error_credential(self):
        """Test handling of credential errors."""
        error = CredentialError("Invalid API key")
        context = {"operation": "credential retrieval"}
        
        self.error_handler._handle_config_error(error, context)
        
        # Should show error about credentials
        self.display_manager.show_error.assert_called_once()
        assert "credentials" in self.display_manager.show_error.call_args[0][0].lower()
    
    def test_handle_config_error_general(self):
        """Test handling of general configuration errors."""
        error = ConfigError("Invalid config format")
        context = {"operation": "config loading"}
        
        self.error_handler._handle_config_error(error, context)
        
        # Should show error about configuration
        self.display_manager.show_error.assert_called_once()
        assert "Configuration error" in self.display_manager.show_error.call_args[0][0]
    
    def test_handle_unknown_error(self):
        """Test handling of unexpected errors."""
        error = ValueError("Unexpected value")
        context = {"operation": "data processing"}
        
        self.error_handler._handle_unknown_error(error, context)
        
        # Should show error to user
        self.display_manager.show_error.assert_called_once()
        assert "Unexpected error" in self.display_manager.show_error.call_args[0][0]
    
    def test_handle_error_routes_api_error(self):
        """Test that handle_error routes API errors correctly."""
        error = APIError("Test error")
        context = {"retry_count": 2}
        
        with patch.object(self.error_handler, '_handle_api_error') as mock_handler:
            self.error_handler.handle_error(error, context)
            mock_handler.assert_called_once_with(error, context)
    
    def test_handle_error_routes_detection_error(self):
        """Test that handle_error routes detection errors correctly."""
        error = GameDetectionError("Test error")
        context = {}
        
        with patch.object(self.error_handler, '_handle_detection_error') as mock_handler:
            self.error_handler.handle_error(error, context)
            mock_handler.assert_called_once_with(error, context)
    
    def test_handle_error_routes_adapter_error(self):
        """Test that handle_error routes adapter errors correctly."""
        error = AdapterError("Test error")
        context = {}
        
        with patch.object(self.error_handler, '_handle_adapter_error') as mock_handler:
            self.error_handler.handle_error(error, context)
            mock_handler.assert_called_once_with(error, context)
    
    def test_handle_error_routes_attribute_error(self):
        """Test that handle_error routes AttributeError as adapter error."""
        error = AttributeError("Method not found")
        context = {}
        
        with patch.object(self.error_handler, '_handle_adapter_error') as mock_handler:
            self.error_handler.handle_error(error, context)
            mock_handler.assert_called_once_with(error, context)
    
    def test_handle_error_routes_capture_error(self):
        """Test that handle_error routes capture errors correctly."""
        error = CaptureError("Test error")
        context = {}
        
        with patch.object(self.error_handler, '_handle_capture_error') as mock_handler:
            self.error_handler.handle_error(error, context)
            mock_handler.assert_called_once_with(error, context)
    
    def test_handle_error_routes_unknown_error(self):
        """Test that handle_error routes unknown errors correctly."""
        error = RuntimeError("Test error")
        context = {}
        
        with patch.object(self.error_handler, '_handle_unknown_error') as mock_handler:
            self.error_handler.handle_error(error, context)
            mock_handler.assert_called_once_with(error, context)
    
    def test_register_default_behavior(self):
        """Test registering default behavior callbacks."""
        callback = Mock()
        
        self.error_handler.register_default_behavior("test_method", callback)
        
        assert "test_method" in self.error_handler._default_behaviors
        assert self.error_handler._default_behaviors["test_method"] == callback
    
    def test_use_default_behavior_with_registered_callback(self):
        """Test using default behavior when callback is registered."""
        callback = Mock()
        context = {"method_name": "test_method", "data": "test"}
        
        self.error_handler.register_default_behavior("test_method", callback)
        self.error_handler._use_default_behavior(context)
        
        callback.assert_called_once_with(context)
    
    def test_use_default_behavior_without_registered_callback(self):
        """Test using default behavior when no callback is registered."""
        context = {"method_name": "unknown_method"}
        
        # Should not raise exception
        self.error_handler._use_default_behavior(context)
    
    def test_use_default_behavior_callback_fails(self):
        """Test handling when default behavior callback fails."""
        callback = Mock(side_effect=Exception("Callback failed"))
        context = {"method_name": "test_method"}
        
        self.error_handler.register_default_behavior("test_method", callback)
        
        # Should not raise exception
        self.error_handler._use_default_behavior(context)
        callback.assert_called_once()
    
    def test_should_retry_true(self):
        """Test should_retry returns True when retries available."""
        context = {"retry_count": 0}
        assert self.error_handler.should_retry(context) is True
        
        context = {"retry_count": 1}
        assert self.error_handler.should_retry(context) is True
    
    def test_should_retry_false(self):
        """Test should_retry returns False when retries exhausted."""
        context = {"retry_count": 2}
        assert self.error_handler.should_retry(context) is False
        
        context = {"retry_count": 3}
        assert self.error_handler.should_retry(context) is False
    
    def test_should_retry_default_context(self):
        """Test should_retry with empty context defaults to retry_count=0."""
        context = {}
        assert self.error_handler.should_retry(context) is True
    
    def test_error_handler_without_display_manager(self):
        """Test ErrorHandler works without display manager."""
        handler = ErrorHandler(display_manager=None)
        error = APIError("Test error")
        context = {"retry_count": 2}
        
        # Should not raise exception
        handler._handle_api_error(error, context)
    
    @patch('time.sleep')
    def test_exponential_backoff_timing(self, mock_sleep):
        """Test exponential backoff delay calculation."""
        error = APIError("Test error")
        
        # First retry: 0.01 * 2^0 = 0.01
        context = {"retry_count": 0}
        self.error_handler._handle_api_error(error, context)
        mock_sleep.assert_called_with(0.01)
        
        # Second retry: 0.01 * 2^1 = 0.02
        context = {"retry_count": 1}
        self.error_handler._handle_api_error(error, context)
        mock_sleep.assert_called_with(0.02)
    
    def test_error_logging(self, caplog):
        """Test that errors are properly logged."""
        with caplog.at_level(logging.ERROR):
            error = APIError("Test API error")
            context = {"retry_count": 2, "operation": "test operation"}
            
            self.error_handler._handle_api_error(error, context)
            
            # Check that error was logged
            assert "API error" in caplog.text
            assert "test operation" in caplog.text
    
    def test_adapter_error_with_fallback(self):
        """Test adapter error handling with registered fallback."""
        fallback_callback = Mock()
        self.error_handler.register_default_behavior("detect_turn_event", fallback_callback)
        
        error = AdapterError("Method failed")
        context = {
            "adapter_name": "TestAdapter",
            "method_name": "detect_turn_event"
        }
        
        self.error_handler._handle_adapter_error(error, context)
        
        # Fallback should be called
        fallback_callback.assert_called_once_with(context)
        self.display_manager.show_warning.assert_called_once()


class TestDisplayManagerErrorMethods:
    """Test suite for DisplayManager error display methods."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.display_manager = Mock()
        self.display_manager.show_recommendation = Mock()
    
    def test_show_error_calls_show_recommendation(self):
        """Test that show_error calls show_recommendation with error prefix."""
        from src.display_manager import DisplayManager
        
        dm = DisplayManager()
        dm.show_recommendation = Mock()
        
        dm.show_error("Test error message")
        
        dm.show_recommendation.assert_called_once()
        call_args = dm.show_recommendation.call_args[0][0]
        assert "ERROR" in call_args
        assert "Test error message" in call_args
    
    def test_show_warning_calls_show_recommendation(self):
        """Test that show_warning calls show_recommendation with warning prefix."""
        from src.display_manager import DisplayManager
        
        dm = DisplayManager()
        dm.show_recommendation = Mock()
        
        dm.show_warning("Test warning message")
        
        dm.show_recommendation.assert_called_once()
        call_args = dm.show_recommendation.call_args[0][0]
        assert "WARNING" in call_args
        assert "Test warning message" in call_args


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
