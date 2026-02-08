"""Tests for Windows API integration layer."""

import pytest
from src.screenshot_capturer import ScreenshotCapturer, InvalidResolutionError, CaptureError
from src.credential_manager import WindowsCredentialManager, CredentialError
from src.models import Rectangle


class TestScreenshotCapturer:
    """Tests for ScreenshotCapturer class."""
    
    def test_capturer_initialization(self):
        """Test that ScreenshotCapturer can be instantiated."""
        capturer = ScreenshotCapturer()
        assert capturer is not None
        assert capturer.MIN_WIDTH == 1280
        assert capturer.MIN_HEIGHT == 720
    
    def test_invalid_resolution_error_raised(self):
        """Test that InvalidResolutionError is raised for small regions."""
        capturer = ScreenshotCapturer()
        small_region = Rectangle(0, 0, 640, 480)
        
        with pytest.raises(InvalidResolutionError):
            capturer.capture(small_region)
    
    def test_validate_capture_rejects_none(self):
        """Test that validate_capture rejects None images."""
        capturer = ScreenshotCapturer()
        assert capturer.validate_capture(None) is False


class TestWindowsCredentialManager:
    """Tests for WindowsCredentialManager class."""
    
    def test_credential_manager_initialization(self):
        """Test that WindowsCredentialManager can be instantiated."""
        manager = WindowsCredentialManager()
        assert manager is not None
    
    def test_get_nonexistent_credential_returns_none(self):
        """Test that getting a non-existent credential returns None."""
        manager = WindowsCredentialManager()
        # Use a unique name that definitely doesn't exist
        result = manager.get_credential("CardGameHelper_NonExistent_Test_12345")
        assert result is None
    
    def test_credential_exists_returns_false_for_nonexistent(self):
        """Test that credential_exists returns False for non-existent credentials."""
        manager = WindowsCredentialManager()
        # Use a unique name that definitely doesn't exist
        result = manager.credential_exists("CardGameHelper_NonExistent_Test_12345")
        assert result is False
    
    def test_set_and_get_credential(self):
        """Test storing and retrieving a credential."""
        manager = WindowsCredentialManager()
        target_name = "CardGameHelper_Test_Credential"
        test_value = "test_api_key_12345"
        
        try:
            # Store credential
            manager.set_credential(target_name, test_value)
            
            # Retrieve credential
            retrieved = manager.get_credential(target_name)
            assert retrieved == test_value
            
            # Check existence
            assert manager.credential_exists(target_name) is True
            
        finally:
            # Cleanup
            manager.delete_credential(target_name)
    
    def test_delete_credential(self):
        """Test deleting a credential."""
        manager = WindowsCredentialManager()
        target_name = "CardGameHelper_Test_Delete"
        test_value = "test_value"
        
        # Store credential
        manager.set_credential(target_name, test_value)
        assert manager.credential_exists(target_name) is True
        
        # Delete credential
        result = manager.delete_credential(target_name)
        assert result is True
        
        # Verify it's gone
        assert manager.credential_exists(target_name) is False
    
    def test_delete_nonexistent_credential_returns_false(self):
        """Test that deleting a non-existent credential returns False."""
        manager = WindowsCredentialManager()
        result = manager.delete_credential("CardGameHelper_NonExistent_Delete_12345")
        assert result is False
