"""Manual test script for system tray functionality.

Run this script to visually test the system tray icon and menu.
The tray icon should appear in the system tray with a context menu.
"""

import tkinter as tk
from src.card_game_helper import CardGameHelper
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


def main():
    """Run the manual test."""
    logger.info("Starting manual system tray test")
    
    # Create the application
    app = CardGameHelper()
    
    # Setup UI (this will also create the system tray)
    app.setup_ui()
    
    logger.info("System tray should now be visible in the taskbar")
    logger.info("Right-click the tray icon to see the menu")
    logger.info("Menu items:")
    logger.info("  - Start: Should be enabled (monitoring not active)")
    logger.info("  - Stop: Should be disabled (monitoring not active)")
    logger.info("  - Show Window: Should be disabled (window is visible)")
    logger.info("  - Hide Window: Should be enabled (window is visible)")
    logger.info("  - Exit: Should always be enabled")
    logger.info("")
    logger.info("Test the following:")
    logger.info("1. Click 'Hide Window' - window should disappear")
    logger.info("2. Right-click tray icon and click 'Show Window' - window should reappear")
    logger.info("3. Close the window (X button) - window should minimize to tray")
    logger.info("4. Right-click tray icon and click 'Show Window' - window should reappear")
    logger.info("5. Click 'Exit' from tray menu - application should close")
    
    # Run the application
    try:
        app.root.mainloop()
    except KeyboardInterrupt:
        logger.info("Interrupted by user")
    finally:
        app.shutdown()
        logger.info("Application shutdown complete")


if __name__ == "__main__":
    main()
