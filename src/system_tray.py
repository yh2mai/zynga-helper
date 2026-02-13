"""System tray icon and menu for Card Game Helper."""

import logging
from typing import Optional, Callable
import pystray
from PIL import Image, ImageDraw
from threading import Thread

logger = logging.getLogger(__name__)


class SystemTray:
    """System tray icon with context menu for quick access to controls."""
    
    def __init__(self):
        """Initialize the system tray icon."""
        self.icon: Optional[pystray.Icon] = None
        self.tray_thread: Optional[Thread] = None
        
        # Callbacks (to be set by application)
        self.on_start_callback: Optional[Callable[[], None]] = None
        self.on_stop_callback: Optional[Callable[[], None]] = None
        self.on_show_callback: Optional[Callable[[], None]] = None
        self.on_hide_callback: Optional[Callable[[], None]] = None
        self.on_exit_callback: Optional[Callable[[], None]] = None
        
        # State
        self._is_monitoring = False
        self._is_window_visible = True
        
        logger.info("System tray initialized")
    
    def _create_icon_image(self) -> Image.Image:
        """
        Create a simple icon image for the system tray.
        
        Returns:
            PIL Image for the tray icon
        """
        # Create a 64x64 icon with a simple design
        width = 64
        height = 64
        image = Image.new('RGB', (width, height), color='white')
        draw = ImageDraw.Draw(image)
        
        # Draw a simple card/game icon (rectangle with corner marks)
        # Outer rectangle
        draw.rectangle([8, 8, 56, 56], outline='black', width=3)
        
        # Corner marks (like playing card corners)
        draw.rectangle([12, 12, 20, 20], fill='black')
        draw.rectangle([44, 12, 52, 20], fill='black')
        draw.rectangle([12, 44, 20, 52], fill='black')
        draw.rectangle([44, 44, 52, 52], fill='black')
        
        # Center symbol (diamond shape)
        draw.polygon([32, 20, 40, 32, 32, 44, 24, 32], fill='red')
        
        return image
    
    def _create_menu(self) -> pystray.Menu:
        """
        Create the context menu for the system tray icon.
        
        Returns:
            pystray.Menu with all menu items
        """
        return pystray.Menu(
            pystray.MenuItem(
                'Start',
                self._on_start_clicked,
                enabled=lambda item: not self._is_monitoring,
                default=False
            ),
            pystray.MenuItem(
                'Stop',
                self._on_stop_clicked,
                enabled=lambda item: self._is_monitoring,
                default=False
            ),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem(
                'Show Window',
                self._on_show_clicked,
                enabled=lambda item: not self._is_window_visible,
                default=False
            ),
            pystray.MenuItem(
                'Hide Window',
                self._on_hide_clicked,
                enabled=lambda item: self._is_window_visible,
                default=False
            ),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem(
                'Exit',
                self._on_exit_clicked,
                default=False
            )
        )
    
    def _on_start_clicked(self, icon, item):
        """Handle Start menu item click."""
        logger.info("System tray: Start clicked")
        
        if self.on_start_callback:
            try:
                self.on_start_callback()
            except Exception as e:
                logger.error(f"Error in start callback: {e}")
    
    def _on_stop_clicked(self, icon, item):
        """Handle Stop menu item click."""
        logger.info("System tray: Stop clicked")
        
        if self.on_stop_callback:
            try:
                self.on_stop_callback()
            except Exception as e:
                logger.error(f"Error in stop callback: {e}")
    
    def _on_show_clicked(self, icon, item):
        """Handle Show Window menu item click."""
        logger.info("System tray: Show window clicked")
        
        if self.on_show_callback:
            try:
                self.on_show_callback()
                self._is_window_visible = True
                # Update menu to reflect new state
                self._update_menu()
            except Exception as e:
                logger.error(f"Error in show callback: {e}")
    
    def _on_hide_clicked(self, icon, item):
        """Handle Hide Window menu item click."""
        logger.info("System tray: Hide window clicked")
        
        if self.on_hide_callback:
            try:
                self.on_hide_callback()
                self._is_window_visible = False
                # Update menu to reflect new state
                self._update_menu()
            except Exception as e:
                logger.error(f"Error in hide callback: {e}")
    
    def _on_exit_clicked(self, icon, item):
        """Handle Exit menu item click."""
        logger.info("System tray: Exit clicked")
        
        if self.on_exit_callback:
            try:
                self.on_exit_callback()
            except Exception as e:
                logger.error(f"Error in exit callback: {e}")
        
        # Stop the tray icon
        self.stop()
    
    def _update_menu(self):
        """Update the menu to reflect current state."""
        if self.icon:
            self.icon.menu = self._create_menu()
            logger.debug("System tray menu updated")
    
    def start(self):
        """Start the system tray icon in a background thread."""
        if self.icon is not None:
            logger.warning("System tray already running")
            return
        
        logger.info("Starting system tray")
        
        # Create the icon
        icon_image = self._create_icon_image()
        menu = self._create_menu()
        
        self.icon = pystray.Icon(
            name="CardGameHelper",
            icon=icon_image,
            title="Card Game Helper",
            menu=menu
        )
        
        # Run in background thread
        self.tray_thread = Thread(target=self._run_tray, daemon=True)
        self.tray_thread.start()
        
        logger.info("System tray started")
    
    def _run_tray(self):
        """Run the system tray icon (blocking call)."""
        try:
            self.icon.run()
        except Exception as e:
            logger.error(f"System tray error: {e}")
    
    def stop(self):
        """Stop the system tray icon."""
        if self.icon is None:
            logger.warning("System tray not running")
            return
        
        logger.info("Stopping system tray")
        
        try:
            self.icon.stop()
            self.icon = None
        except Exception as e:
            logger.error(f"Error stopping system tray: {e}")
        
        logger.info("System tray stopped")
    
    def set_monitoring_state(self, is_monitoring: bool):
        """
        Update the tray menu to reflect monitoring state.
        
        Args:
            is_monitoring: True if monitoring is active, False otherwise
        """
        self._is_monitoring = is_monitoring
        self._update_menu()
        logger.debug(f"System tray monitoring state updated: {is_monitoring}")
    
    def set_window_visible(self, is_visible: bool):
        """
        Update the tray menu to reflect window visibility state.
        
        Args:
            is_visible: True if window is visible, False otherwise
        """
        self._is_window_visible = is_visible
        self._update_menu()
        logger.debug(f"System tray window visibility updated: {is_visible}")
    
    def set_start_callback(self, callback: Callable[[], None]):
        """
        Set the callback for Start menu item.
        
        Args:
            callback: Function to call when Start is clicked
        """
        self.on_start_callback = callback
    
    def set_stop_callback(self, callback: Callable[[], None]):
        """
        Set the callback for Stop menu item.
        
        Args:
            callback: Function to call when Stop is clicked
        """
        self.on_stop_callback = callback
    
    def set_show_callback(self, callback: Callable[[], None]):
        """
        Set the callback for Show Window menu item.
        
        Args:
            callback: Function to call when Show is clicked
        """
        self.on_show_callback = callback
    
    def set_hide_callback(self, callback: Callable[[], None]):
        """
        Set the callback for Hide Window menu item.
        
        Args:
            callback: Function to call when Hide is clicked
        """
        self.on_hide_callback = callback
    
    def set_exit_callback(self, callback: Callable[[], None]):
        """
        Set the callback for Exit menu item.
        
        Args:
            callback: Function to call when Exit is clicked
        """
        self.on_exit_callback = callback
