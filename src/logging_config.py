"""Logging configuration with rotating file handler."""

import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path


class Logger:
    """Structured logging with rotation."""
    
    def __init__(self, log_level: str = "INFO"):
        """
        Initialize Logger with rotating file handler.
        
        Args:
            log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        """
        self.log_path = Path.home() / "AppData" / "Local" / "CardGameHelper" / "logs"
        self.max_size = 10 * 1024 * 1024  # 10 MB
        self.log_level = log_level
        self._setup_rotating_handler()
    
    def _setup_rotating_handler(self):
        """Configures rotating file handler."""
        # Create logs directory
        self.log_path.mkdir(parents=True, exist_ok=True)
        
        # Configure root logger
        logger = logging.getLogger("CardGameHelper")
        logger.setLevel(getattr(logging, self.log_level.upper()))
        
        # Remove existing handlers to avoid duplicates
        logger.handlers.clear()
        
        # Create rotating file handler (10 MB max, 3 backup files)
        handler = RotatingFileHandler(
            self.log_path / "app.log",
            maxBytes=self.max_size,
            backupCount=3
        )
        
        # Create console handler for development
        console_handler = logging.StreamHandler()
        
        # Create structured logging format
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)
        
        # Add handlers to logger
        logger.addHandler(handler)
        logger.addHandler(console_handler)
        
        self.logger = logger
    
    def get_logger(self) -> logging.Logger:
        """
        Get the configured logger instance.
        
        Returns:
            Configured logger instance
        """
        return self.logger


def setup_logging(log_level: str = "INFO") -> logging.Logger:
    """
    Configure logging with rotating file handler (backward compatibility).
    
    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
    
    Returns:
        Configured logger instance
    """
    logger_instance = Logger(log_level)
    return logger_instance.get_logger()
