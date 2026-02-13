"""Tests for logging configuration."""

import pytest
import logging
from pathlib import Path
from src.logging_config import setup_logging, Logger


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


# Tests for Logger class
def test_logger_class_initialization():
    """Test Logger class initialization."""
    logger_instance = Logger("INFO")
    
    assert logger_instance is not None
    assert logger_instance.log_path == Path.home() / "AppData" / "Local" / "CardGameHelper" / "logs"
    assert logger_instance.max_size == 10 * 1024 * 1024  # 10 MB
    assert logger_instance.log_level == "INFO"


def test_logger_class_creates_directory():
    """Test that Logger class creates the logs directory."""
    logger_instance = Logger("DEBUG")
    
    assert logger_instance.log_path.exists()
    assert logger_instance.log_path.is_dir()


def test_logger_class_get_logger():
    """Test Logger class get_logger method."""
    logger_instance = Logger("INFO")
    logger = logger_instance.get_logger()
    
    assert logger is not None
    assert logger.name == "CardGameHelper"
    assert logger.level == logging.INFO
    assert len(logger.handlers) == 2  # File and console handlers


def test_logger_class_rotating_handler_configuration():
    """Test that Logger class configures rotating handler correctly."""
    logger_instance = Logger("INFO")
    logger = logger_instance.get_logger()
    
    # Find the rotating file handler
    rotating_handler = None
    for handler in logger.handlers:
        if isinstance(handler, logging.handlers.RotatingFileHandler):
            rotating_handler = handler
            break
    
    assert rotating_handler is not None
    assert rotating_handler.maxBytes == 10 * 1024 * 1024  # 10 MB
    assert rotating_handler.backupCount == 3


def test_logger_class_structured_format():
    """Test that Logger class uses structured logging format."""
    logger_instance = Logger("INFO")
    logger = logger_instance.get_logger()
    
    # Check that handlers have formatters
    for handler in logger.handlers:
        assert handler.formatter is not None
        # Verify format string contains expected components
        format_str = handler.formatter._fmt
        assert '%(asctime)s' in format_str
        assert '%(name)s' in format_str
        assert '%(levelname)s' in format_str
        assert '%(message)s' in format_str


def test_logger_class_writes_to_file():
    """Test that Logger class actually writes to file."""
    logger_instance = Logger("INFO")
    logger = logger_instance.get_logger()
    test_message = "Test log message from Logger class"
    
    logger.info(test_message)
    
    log_path = Path.home() / "AppData" / "Local" / "CardGameHelper" / "logs" / "app.log"
    assert log_path.exists()
    
    # Read the log file and verify message was written
    with open(log_path, 'r') as f:
        log_content = f.read()
        assert test_message in log_content
