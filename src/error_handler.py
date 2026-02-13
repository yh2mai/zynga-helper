"""Error Handler component for Card Game Helper."""

import logging
import time
from typing import Any, Dict, Optional, Callable
from src.llm_provider import APIError
from src.config_manager import ConfigError
from src.credential_manager import CredentialError
from src.screenshot_capturer import CaptureError, InvalidResolutionError


logger = logging.getLogger(__name__)


class GameDetectionError(Exception):
    """Raised when game detection fails."""
    pass


class AdapterError(Exception):
    """Raised when game adapter operations fail."""
    pass


class ErrorHandler:
    """Centralized error handling for Card Game Helper."""
    
    def __init__(
        self,
        display_manager: Optional[Any] = None,
        max_retries: int = 2,
        base_backoff: float = 1.0
    ):
        """
        Initialize Error Handler.
        
        Args:
            display_manager: DisplayManager instance for showing error messages to user
            max_retries: Maximum number of retry attempts for recoverable errors
            base_backoff: Base delay in seconds for exponential backoff
        """
        self.display_manager = display_manager
        self.max_retries = max_retries
        self.base_backoff = base_backoff
        self._default_behaviors: Dict[str, Callable] = {}
        
        logger.info(f"ErrorHandler initialized with max_retries={max_retries}, base_backoff={base_backoff}s")
    
    def handle_error(self, error: Exception, context: Dict[str, Any]) -> None:
        """
        Routes errors to appropriate handlers.
        
        Args:
            error: The exception that occurred
            context: Additional context about the error (e.g., retry_count, operation, etc.)
        """
        logger.debug(f"Handling error: {type(error).__name__} with context: {context}")
        
        if isinstance(error, APIError):
            self._handle_api_error(error, context)
        elif isinstance(error, GameDetectionError):
            self._handle_detection_error(error, context)
        elif isinstance(error, (AdapterError, AttributeError)):
            # AttributeError can occur when adapter methods fail
            self._handle_adapter_error(error, context)
        elif isinstance(error, (CaptureError, InvalidResolutionError)):
            # Screenshot capture errors
            self._handle_capture_error(error, context)
        elif isinstance(error, (ConfigError, CredentialError)):
            # Configuration and credential errors
            self._handle_config_error(error, context)
        else:
            self._handle_unknown_error(error, context)
    
    def _handle_api_error(self, error: APIError, context: Dict[str, Any]) -> None:
        """
        Handles LLM API errors with retry logic.
        
        Args:
            error: The API error that occurred
            context: Error context including retry_count
        """
        retry_count = context.get("retry_count", 0)
        operation = context.get("operation", "API request")
        
        logger.error(
            f"API error during {operation}: {error}",
            extra={"retry_count": retry_count, "context": context}
        )
        
        if retry_count < self.max_retries:
            # Calculate exponential backoff delay
            delay = self.base_backoff * (2 ** retry_count)
            logger.info(f"Retrying {operation} in {delay}s (attempt {retry_count + 1}/{self.max_retries})")
            time.sleep(delay)
            # Caller should retry the operation
        else:
            # All retries exhausted
            logger.error(f"All retry attempts exhausted for {operation}")
            if self.display_manager:
                self.display_manager.show_error("API unavailable - please check your connection and API key")
            # Continue monitoring - don't crash
    
    def _handle_detection_error(self, error: GameDetectionError, context: Dict[str, Any]) -> None:
        """
        Handles game detection failures with warnings.
        
        Args:
            error: The detection error that occurred
            context: Error context
        """
        operation = context.get("operation", "game detection")
        
        logger.warning(
            f"Detection failed during {operation}: {error}",
            extra={"context": context}
        )
        
        if self.display_manager:
            self.display_manager.show_warning("Game not detected - ensure the game is running and visible")
        
        # Continue monitoring - this is a recoverable error
        logger.debug("Continuing monitoring after detection failure")
    
    def _handle_adapter_error(self, error: Exception, context: Dict[str, Any]) -> None:
        """
        Handles adapter method failures with fallbacks.
        
        Args:
            error: The adapter error that occurred
            context: Error context including adapter_name, method_name
        """
        adapter_name = context.get("adapter_name", "unknown")
        method_name = context.get("method_name", "unknown")
        
        logger.error(
            f"Adapter error in {adapter_name}.{method_name}: {error}",
            extra={"context": context},
            exc_info=True
        )
        
        # Fall back to safe defaults
        self._use_default_behavior(context)
        
        if self.display_manager:
            self.display_manager.show_warning(f"Adapter error - using default behavior")
    
    def _handle_capture_error(self, error: Exception, context: Dict[str, Any]) -> None:
        """
        Handles screenshot capture errors.
        
        Args:
            error: The capture error that occurred
            context: Error context
        """
        operation = context.get("operation", "screenshot capture")
        
        logger.error(
            f"Capture error during {operation}: {error}",
            extra={"context": context}
        )
        
        if isinstance(error, InvalidResolutionError):
            logger.warning("Screenshot resolution below minimum requirements")
            if self.display_manager:
                self.display_manager.show_warning("Screenshot quality too low - adjust game window size")
        else:
            if self.display_manager:
                self.display_manager.show_warning("Screenshot capture failed - retrying on next turn")
        
        # Continue monitoring
        logger.debug("Continuing monitoring after capture error")
    
    def _handle_config_error(self, error: Exception, context: Dict[str, Any]) -> None:
        """
        Handles configuration and credential errors.
        
        Args:
            error: The configuration error that occurred
            context: Error context
        """
        operation = context.get("operation", "configuration")
        
        logger.error(
            f"Configuration error during {operation}: {error}",
            extra={"context": context}
        )
        
        if self.display_manager:
            if isinstance(error, CredentialError):
                self.display_manager.show_error("Invalid credentials - please check your API key")
            else:
                self.display_manager.show_error("Configuration error - please check your settings")
    
    def _handle_unknown_error(self, error: Exception, context: Dict[str, Any]) -> None:
        """
        Handles unexpected errors.
        
        Args:
            error: The unexpected error that occurred
            context: Error context
        """
        operation = context.get("operation", "unknown operation")
        
        logger.error(
            f"Unexpected error during {operation}: {type(error).__name__}: {error}",
            extra={"context": context},
            exc_info=True
        )
        
        if self.display_manager:
            self.display_manager.show_error("Unexpected error occurred - check logs for details")
        
        # Continue monitoring - try to recover gracefully
        logger.info("Attempting to continue after unexpected error")
    
    def _use_default_behavior(self, context: Dict[str, Any]) -> None:
        """
        Falls back to safe default behavior when adapter fails.
        
        Args:
            context: Error context that may contain fallback information
        """
        method_name = context.get("method_name", "unknown")
        
        logger.info(f"Using default behavior for {method_name}")
        
        # Check if a default behavior callback is registered
        if method_name in self._default_behaviors:
            try:
                self._default_behaviors[method_name](context)
                logger.debug(f"Default behavior executed for {method_name}")
            except Exception as e:
                logger.error(f"Default behavior failed for {method_name}: {e}")
        else:
            logger.warning(f"No default behavior registered for {method_name}")
    
    def register_default_behavior(self, method_name: str, callback: Callable) -> None:
        """
        Registers a default behavior callback for adapter method failures.
        
        Args:
            method_name: Name of the adapter method
            callback: Function to call when the method fails
        """
        self._default_behaviors[method_name] = callback
        logger.debug(f"Registered default behavior for {method_name}")
    
    def should_retry(self, context: Dict[str, Any]) -> bool:
        """
        Determines if an operation should be retried based on context.
        
        Args:
            context: Error context including retry_count
            
        Returns:
            True if operation should be retried, False otherwise
        """
        retry_count = context.get("retry_count", 0)
        return retry_count < self.max_retries
