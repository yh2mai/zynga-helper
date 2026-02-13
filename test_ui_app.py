"""Test application to demonstrate the main window UI."""

import tkinter as tk
import logging
from src.card_game_helper import CardGameHelper
from src.logging_config import setup_logging


def main():
    """Main entry point for UI test application."""
    # Setup logging
    logger = setup_logging(log_level='INFO')
    logger.info("Starting Card Game Helper UI Test")
    
    # Create CardGameHelper instance
    app = CardGameHelper()
    
    # Setup UI
    main_window = app.setup_ui()
    
    # Show available adapters
    adapters = app.get_available_adapters()
    logger.info(f"Available adapters: {adapters}")
    
    # Load default adapter if available
    if adapters:
        try:
            app.load_adapter(adapters[0])
            logger.info(f"Loaded adapter: {adapters[0]}")
        except Exception as e:
            logger.error(f"Failed to load adapter: {e}")
    
    # Start the UI event loop
    logger.info("Starting UI event loop")
    app.root.mainloop()
    
    # Cleanup
    logger.info("UI closed, cleaning up")
    app.shutdown()


if __name__ == "__main__":
    main()
