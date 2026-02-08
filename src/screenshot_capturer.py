"""Screenshot capture functionality using Windows API."""

import win32gui
import win32ui
import win32con
from PIL import Image
from typing import Optional
from src.models import Rectangle


class ScreenshotCapturer:
    """Captures screenshots using Windows API."""
    
    MIN_WIDTH = 1280
    MIN_HEIGHT = 720
    
    def capture(self, region: Rectangle) -> Image.Image:
        """
        Captures screenshot of specified region.
        Uses Windows GDI for performance.
        
        Args:
            region: Rectangle defining the screen region to capture
            
        Returns:
            PIL Image of the captured region
            
        Raises:
            InvalidResolutionError: If captured region is below minimum resolution
            CaptureError: If capture fails
        """
        if region.width < self.MIN_WIDTH or region.height < self.MIN_HEIGHT:
            raise InvalidResolutionError(
                f"Region {region.width}x{region.height} is below minimum "
                f"{self.MIN_WIDTH}x{self.MIN_HEIGHT}"
            )
        
        try:
            # Get device contexts
            hdesktop = win32gui.GetDesktopWindow()
            desktop_dc = win32gui.GetWindowDC(hdesktop)
            img_dc = win32ui.CreateDCFromHandle(desktop_dc)
            mem_dc = img_dc.CreateCompatibleDC()
            
            # Create bitmap
            screenshot = win32ui.CreateBitmap()
            screenshot.CreateCompatibleBitmap(img_dc, region.width, region.height)
            mem_dc.SelectObject(screenshot)
            
            # Copy screen region to bitmap
            mem_dc.BitBlt(
                (0, 0),
                (region.width, region.height),
                img_dc,
                (region.x, region.y),
                win32con.SRCCOPY
            )
            
            # Convert to PIL Image
            bmpinfo = screenshot.GetInfo()
            bmpstr = screenshot.GetBitmapBits(True)
            img = Image.frombuffer(
                'RGB',
                (bmpinfo['bmWidth'], bmpinfo['bmHeight']),
                bmpstr,
                'raw',
                'BGRX',
                0,
                1
            )
            
            # Cleanup
            mem_dc.DeleteDC()
            win32gui.DeleteObject(screenshot.GetHandle())
            win32gui.ReleaseDC(hdesktop, desktop_dc)
            
            # Validate capture
            if not self.validate_capture(img):
                raise CaptureError("Captured image failed validation")
            
            return img
            
        except Exception as e:
            raise CaptureError(f"Failed to capture region: {e}")
    
    def capture_window(self, window: int) -> Image.Image:
        """
        Captures entire window content.
        
        Args:
            window: Window handle (HWND)
            
        Returns:
            PIL Image of the window
            
        Raises:
            CaptureError: If capture fails
        """
        try:
            # Get window dimensions
            left, top, right, bottom = win32gui.GetWindowRect(window)
            width = right - left
            height = bottom - top
            
            # Check if window is visible
            if not win32gui.IsWindowVisible(window):
                raise CaptureError("Window is not visible")
            
            # Get device contexts
            hwnd_dc = win32gui.GetWindowDC(window)
            mfc_dc = win32ui.CreateDCFromHandle(hwnd_dc)
            save_dc = mfc_dc.CreateCompatibleDC()
            
            # Create bitmap
            bitmap = win32ui.CreateBitmap()
            bitmap.CreateCompatibleBitmap(mfc_dc, width, height)
            save_dc.SelectObject(bitmap)
            
            # Copy window content to bitmap
            result = save_dc.BitBlt(
                (0, 0),
                (width, height),
                mfc_dc,
                (0, 0),
                win32con.SRCCOPY
            )
            
            if result is None:
                # Window might be partially obscured
                # Mark as incomplete but still return what we captured
                pass
            
            # Convert to PIL Image
            bmpinfo = bitmap.GetInfo()
            bmpstr = bitmap.GetBitmapBits(True)
            img = Image.frombuffer(
                'RGB',
                (bmpinfo['bmWidth'], bmpinfo['bmHeight']),
                bmpstr,
                'raw',
                'BGRX',
                0,
                1
            )
            
            # Add metadata for incomplete captures
            if result is None:
                img.is_incomplete = True
                img.visible_region = Rectangle(0, 0, width, height)
            else:
                img.is_incomplete = False
            
            # Cleanup
            save_dc.DeleteDC()
            mfc_dc.DeleteDC()
            win32gui.ReleaseDC(window, hwnd_dc)
            win32gui.DeleteObject(bitmap.GetHandle())
            
            return img
            
        except Exception as e:
            raise CaptureError(f"Failed to capture window: {e}")
    
    def validate_capture(self, image: Image.Image) -> bool:
        """
        Checks if capture is complete and valid.
        
        Args:
            image: PIL Image to validate
            
        Returns:
            True if image is valid, False otherwise
        """
        # Check if image exists
        if image is None:
            return False
        
        # Check if image has valid dimensions
        if image.width < self.MIN_WIDTH or image.height < self.MIN_HEIGHT:
            return False
        
        # Check if image is not blank (all black or all white)
        extrema = image.convert('L').getextrema()
        if extrema[0] == extrema[1]:  # All pixels same value
            return False
        
        # Check if image has reasonable variance (not corrupted)
        # A valid game screenshot should have some color variation
        histogram = image.histogram()
        # If more than 95% of pixels are the same color, likely invalid
        max_count = max(histogram)
        total_pixels = image.width * image.height
        if max_count > (total_pixels * 0.95):
            return False
        
        return True


class InvalidResolutionError(Exception):
    """Raised when captured region is below minimum resolution."""
    pass


class CaptureError(Exception):
    """Raised when screenshot capture fails."""
    pass
