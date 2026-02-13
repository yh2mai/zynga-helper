"""Simple GUI test for Card Game Helper components."""

import tkinter as tk
from tkinter import ttk, messagebox
import threading
from pathlib import Path
from PIL import Image, ImageTk

from src.screenshot_capturer import ScreenshotCapturer
from src.models import Rectangle
from plugins.zynga_poker_adapter import ZyngaPokerAdapter


class SimpleGameHelperGUI:
    """Simple GUI for testing Card Game Helper components."""
    
    def __init__(self, root):
        self.root = root
        self.root.title("Card Game Helper - Test GUI")
        self.root.geometry("600x500")
        
        # Initialize components
        self.capturer = ScreenshotCapturer()
        self.adapter = ZyngaPokerAdapter()
        self.monitoring = False
        self.monitor_thread = None
        
        self.setup_ui()
    
    def setup_ui(self):
        """Setup the user interface."""
        # Title
        title_label = tk.Label(
            self.root,
            text="Card Game Helper - Test Interface",
            font=("Arial", 16, "bold")
        )
        title_label.pack(pady=10)
        
        # Game adapter info
        adapter_frame = ttk.LabelFrame(self.root, text="Game Adapter", padding=10)
        adapter_frame.pack(fill="x", padx=10, pady=5)
        
        adapter_label = tk.Label(
            adapter_frame,
            text=f"Active Game: {self.adapter.get_game_name()}",
            font=("Arial", 10)
        )
        adapter_label.pack()
        
        # Control buttons
        control_frame = ttk.LabelFrame(self.root, text="Controls", padding=10)
        control_frame.pack(fill="x", padx=10, pady=5)
        
        self.start_button = tk.Button(
            control_frame,
            text="Start Monitoring",
            command=self.start_monitoring,
            bg="#4CAF50",
            fg="white",
            font=("Arial", 12, "bold"),
            width=20,
            height=2
        )
        self.start_button.pack(side="left", padx=5)
        
        self.stop_button = tk.Button(
            control_frame,
            text="Stop Monitoring",
            command=self.stop_monitoring,
            bg="#f44336",
            fg="white",
            font=("Arial", 12, "bold"),
            width=20,
            height=2,
            state="disabled"
        )
        self.stop_button.pack(side="left", padx=5)
        
        # Status display
        status_frame = ttk.LabelFrame(self.root, text="Status", padding=10)
        status_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        self.status_text = tk.Text(
            status_frame,
            height=10,
            wrap="word",
            font=("Courier", 9)
        )
        self.status_text.pack(fill="both", expand=True)
        
        # Test buttons
        test_frame = ttk.LabelFrame(self.root, text="Component Tests", padding=10)
        test_frame.pack(fill="x", padx=10, pady=5)
        
        test_window_btn = tk.Button(
            test_frame,
            text="Detect Game Window",
            command=self.test_detect_window
        )
        test_window_btn.pack(side="left", padx=5)
        
        test_screenshot_btn = tk.Button(
            test_frame,
            text="Test Screenshot",
            command=self.test_screenshot
        )
        test_screenshot_btn.pack(side="left", padx=5)
        
        test_turn_btn = tk.Button(
            test_frame,
            text="Test Turn Detection",
            command=self.test_turn_detection
        )
        test_turn_btn.pack(side="left", padx=5)
        
        self.log_status("Card Game Helper initialized")
        self.log_status(f"Adapter loaded: {self.adapter.get_game_name()}")
    
    def log_status(self, message):
        """Add a message to the status log."""
        self.status_text.insert("end", f"{message}\n")
        self.status_text.see("end")
        self.root.update()
    
    def start_monitoring(self):
        """Start game monitoring."""
        self.monitoring = True
        self.start_button.config(state="disabled")
        self.stop_button.config(state="normal")
        self.log_status("=== Monitoring Started ===")
        
        # Start monitoring in background thread
        self.monitor_thread = threading.Thread(target=self.monitor_loop, daemon=True)
        self.monitor_thread.start()
    
    def stop_monitoring(self):
        """Stop game monitoring."""
        self.monitoring = False
        self.start_button.config(state="normal")
        self.stop_button.config(state="disabled")
        self.log_status("=== Monitoring Stopped ===")
    
    def monitor_loop(self):
        """Main monitoring loop."""
        import time
        
        while self.monitoring:
            try:
                # Detect game window
                window = self.adapter.detect_game_window()
                
                if window:
                    self.root.after(0, self.log_status, f"Game window found: {window}")
                    
                    # Check for turn event
                    is_turn = self.adapter.detect_turn_event(window)
                    
                    if is_turn:
                        self.root.after(0, self.log_status, ">>> YOUR TURN DETECTED! <<<")
                        # In full implementation, would capture and analyze here
                else:
                    self.root.after(0, self.log_status, "Game window not found")
                
                time.sleep(2)  # Poll every 2 seconds
                
            except Exception as e:
                self.root.after(0, self.log_status, f"Error: {e}")
                time.sleep(2)
    
    def test_detect_window(self):
        """Test game window detection."""
        self.log_status("Testing window detection...")
        window = self.adapter.detect_game_window()
        
        if window:
            self.log_status(f"✓ Game window found: {window}")
        else:
            self.log_status("✗ Game window not found")
            messagebox.showinfo(
                "Window Not Found",
                "Zynga Poker window not detected.\n\n"
                "Make sure the game is running in a browser or desktop client."
            )
    
    def test_screenshot(self):
        """Test screenshot capture."""
        self.log_status("Testing screenshot capture...")
        
        try:
            # Capture a test region
            test_region = Rectangle(0, 0, 1280, 720)
            screenshot = self.capturer.capture(test_region)
            
            # Save screenshot
            output_path = Path("test_screenshot.png")
            screenshot.save(output_path)
            
            self.log_status(f"✓ Screenshot captured: {screenshot.width}x{screenshot.height}")
            self.log_status(f"  Saved to: {output_path.absolute()}")
            
            messagebox.showinfo(
                "Screenshot Captured",
                f"Screenshot saved to:\n{output_path.absolute()}"
            )
            
        except Exception as e:
            self.log_status(f"✗ Screenshot failed: {e}")
            messagebox.showerror("Error", f"Screenshot capture failed:\n{e}")
    
    def test_turn_detection(self):
        """Test turn detection."""
        self.log_status("Testing turn detection...")
        
        window = self.adapter.detect_game_window()
        
        if not window:
            self.log_status("✗ Cannot test - game window not found")
            messagebox.showwarning(
                "Window Not Found",
                "Please start Zynga Poker first"
            )
            return
        
        is_turn = self.adapter.detect_turn_event(window)
        
        if is_turn:
            self.log_status("✓ Turn detected!")
            messagebox.showinfo("Turn Detected", "It appears to be your turn!")
        else:
            self.log_status("✗ Turn not detected")
            messagebox.showinfo("No Turn", "Turn not detected at this time")


def main():
    """Main entry point for test GUI."""
    root = tk.Tk()
    app = SimpleGameHelperGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
