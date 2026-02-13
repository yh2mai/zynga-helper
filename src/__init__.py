"""Card Game Helper - AI-powered card game assistant."""

__version__ = "0.1.0"

from src.screenshot_capturer import ScreenshotCapturer, InvalidResolutionError, CaptureError
from src.credential_manager import WindowsCredentialManager, CredentialError
from src.llm_provider import LLMProvider, OpenAIProvider, ClaudeProvider, GeminiProvider, APIError
from src.error_handler import ErrorHandler, GameDetectionError, AdapterError

__all__ = [
    'ScreenshotCapturer',
    'InvalidResolutionError',
    'CaptureError',
    'WindowsCredentialManager',
    'CredentialError',
    'LLMProvider',
    'OpenAIProvider',
    'ClaudeProvider',
    'GeminiProvider',
    'APIError',
    'ErrorHandler',
    'GameDetectionError',
    'AdapterError',
]
