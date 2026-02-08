"""Card Game Helper - Main Entry Point

This is the main entry point for the Card Game Helper application.
"""

import sys
import argparse
import logging
from pathlib import Path

from src.logging_config import setup_logging
from src.screenshot_capturer import ScreenshotCapturer, CaptureError
from src.credential_manager import WindowsCredentialManager
from src.models import Rectangle


def main():
    """Main application entry point."""
    # Parse command-line arguments
    parser = argparse.ArgumentParser(
        description='Card Game Helper - AI-powered card game assistant'
    )
    parser.add_argument(
        '--debug',
        action='store_true',
        help='Enable debug logging'
    )
    parser.add_argument(
        '--test-screenshot',
        action='store_true',
        help='Test screenshot capture functionality'
    )
    parser.add_argument(
        '--test-credentials',
        action='store_true',
        help='Test credential manager functionality'
    )
    
    args = parser.parse_args()
    
    # Setup logging
    log_level = 'DEBUG' if args.debug else 'INFO'
    logger = setup_logging(log_level=log_level)
    
    logger.info("Card Game Helper starting...")
    logger.info(f"Python version: {sys.version}")
    logger.info(f"Platform: {sys.platform}")
    
    try:
        # Test mode: Screenshot capture
        if args.test_screenshot:
            test_screenshot_capture(logger)
            return 0
        
        # Test mode: Credential manager
        if args.test_credentials:
            test_credential_manager(logger)
            return 0
        
        # Normal mode: Launch application
        logger.info("Launching Card Game Helper...")
        logger.warning("Full application not yet implemented.")
        logger.info("Core components available:")
        logger.info("  - Screenshot Capturer (Windows API)")
        logger.info("  - Credential Manager (Windows Credential Manager)")
        logger.info("")
        logger.info("To test components, use:")
        logger.info("  python main.py --test-screenshot")
        logger.info("  python main.py --test-credentials")
        
        return 0
        
    except KeyboardInterrupt:
        logger.info("Application interrupted by user")
        return 0
    except Exception as e:
        logger.error(f"Unexpected error: {e}", exc_info=True)
        return 1


def test_screenshot_capture(logger):
    """Test screenshot capture functionality."""
    logger.info("Testing screenshot capture...")
    
    try:
        capturer = ScreenshotCapturer()
        logger.info(f"Screenshot capturer initialized")
        logger.info(f"Minimum resolution: {capturer.MIN_WIDTH}x{capturer.MIN_HEIGHT}")
        
        # Test with a small region (top-left corner of screen)
        test_region = Rectangle(0, 0, 1280, 720)
        logger.info(f"Capturing region: {test_region}")
        
        screenshot = capturer.capture(test_region)
        logger.info(f"Screenshot captured: {screenshot.width}x{screenshot.height}")
        
        # Validate the capture
        is_valid = capturer.validate_capture(screenshot)
        logger.info(f"Screenshot validation: {'PASSED' if is_valid else 'FAILED'}")
        
        # Save screenshot for inspection
        output_path = Path("test_screenshot.png")
        screenshot.save(output_path)
        logger.info(f"Screenshot saved to: {output_path.absolute()}")
        
        logger.info("Screenshot capture test completed successfully!")
        
    except CaptureError as e:
        logger.error(f"Screenshot capture failed: {e}")
    except Exception as e:
        logger.error(f"Unexpected error during screenshot test: {e}", exc_info=True)


def test_credential_manager(logger):
    """Test credential manager functionality."""
    logger.info("Testing credential manager...")
    
    try:
        manager = WindowsCredentialManager()
        logger.info("Credential manager initialized")
        
        # Test credential name
        test_name = "CardGameHelper_Test_API_Key"
        test_value = "sk-test-1234567890abcdef"
        
        # Store credential
        logger.info(f"Storing test credential: {test_name}")
        manager.set_credential(test_name, test_value)
        logger.info("Credential stored successfully")
        
        # Retrieve credential
        logger.info(f"Retrieving credential: {test_name}")
        retrieved = manager.get_credential(test_name)
        
        if retrieved == test_value:
            logger.info("Credential retrieved successfully and matches!")
        else:
            logger.error(f"Credential mismatch! Expected: {test_value}, Got: {retrieved}")
        
        # Check existence
        exists = manager.credential_exists(test_name)
        logger.info(f"Credential exists check: {exists}")
        
        # Delete credential
        logger.info(f"Deleting test credential: {test_name}")
        deleted = manager.delete_credential(test_name)
        logger.info(f"Credential deleted: {deleted}")
        
        # Verify deletion
        exists_after = manager.credential_exists(test_name)
        logger.info(f"Credential exists after deletion: {exists_after}")
        
        logger.info("Credential manager test completed successfully!")
        
    except Exception as e:
        logger.error(f"Unexpected error during credential test: {e}", exc_info=True)


if __name__ == "__main__":
    sys.exit(main())
