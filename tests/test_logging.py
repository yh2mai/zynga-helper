"""Tests for logging configuration."""

import pytest
import logging
from pathlib import Path
from src.logging_config import setup_logging


def test_logging_setup():
    """Test that logging is configured correctly."""
    logger = setup_logging("INFO")
    
    assert logger is not None
    assert logger.name == "CardGameHelper"
    assert logger.level == logging.INFO
    assert len(logger.handlers) == 2  # File and console handlers


def test_logging_creates_directory():
    """Test that logging creates the logs directory."""
    logger = setup_logging("DEBUG")
    
    log_path = Path.home() / "AppData" / "Local" / "CardGameHelper" / "logs"
    assert log_path.exists()
    assert log_path.is_dir()


def test_logging_level_configuration():
    """Test different logging levels."""
    logger = setup_logging("WARNING")
    assert logger.level == logging.WARNING
    
    logger = setup_logging("ERROR")
    assert logger.level == logging.ERROR
    
    logger = setup_logging("DEBUG")
    assert logger.level == logging.DEBUG


def test_logging_writes_to_file():
    """Test that logging actually writes to file."""
    logger = setup_logging("INFO")
    test_message = "Test log message for verification"
    
    logger.info(test_message)
    
    log_path = Path.home() / "AppData" / "Local" / "CardGameHelper" / "logs" / "app.log"
    assert log_path.exists()
    
    # Read the log file and verify message was written
    with open(log_path, 'r') as f:
        log_content = f.read()
        assert test_message in log_content
