"""Card Game Helper - AI-powered card game assistant."""

__version__ = "0.1.0"

from src.screenshot_capturer import ScreenshotCapturer, InvalidResolutionError, CaptureError
from src.credential_manager import WindowsCredentialManager, CredentialError

__all__ = [
    'ScreenshotCapturer',
    'InvalidResolutionError',
    'CaptureError',
    'WindowsCredentialManager',
    'CredentialError',
]
