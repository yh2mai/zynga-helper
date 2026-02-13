"""Game Monitor component for Card Game Helper."""

import time
import logging
import threading
from typing import Optional, Callable

from src.interfaces import IGameAdapter
from src.screenshot_capturer import ScreenshotCapturer
from src.llm_analyzer import LLMAnalyzer


logger = logging.getLogger(__name__)


class GameMonitor:
    """Monitors game state and coordinates turn detection."""
    
    def __init__(
        self, 
        adapter: IGameAdapter,
        capturer: Optional[ScreenshotCapturer] = None,
        analyzer: Optional[LLMAnalyzer] = None,
        poll_interval: float = 0.1
    ):
        """
        Initialize Game Monitor.
        
        Args:
            adapter: Game adapter for game-specific detection logic
            capturer: Screenshot capturer instance (optional, created if not provided)
            analyzer: LLM analyzer instance (optional, set later if not provided)
            poll_interval: Polling interval in seconds (default 100ms)
        """
        self.adapter = adapter
        self.capturer = capturer or ScreenshotCapturer()
        self.analyzer = analyzer
        self.poll_interval = poll_interval
        
        self.is_running = False
        self.monitor_thread: Optional[threading.Thread] = None
        self._lock = threading.Lock()
        
        logger.info(f"GameMonitor initialized for {adapter.get_game_name()}")
    
    def set_analyzer(self, analyzer: LLMAnalyzer):
        """
        Set the LLM analyzer instance.
        
        Args:
            analyzer: LLM analyzer to use for game state analysis
        """
        self.analyzer = analyzer
        logger.debug("LLM analyzer set for GameMonitor")
    
    def start(self):
        """Starts monitoring in background thread."""
        with self._lock:
            if self.is_running:
                logger.warning("GameMonitor already running")
                return
            
            self.is_running = True
            self.monitor_thread = threading.Thread(
                target=self._monitor_loop,
                daemon=True,
                name="GameMonitorThread"
            )
            self.monitor_thread.start()
            
            logger.info(f"GameMonitor started for {self.adapter.get_game_name()}")
    
    def stop(self):
        """Stops monitoring and cleans up resources."""
        with self._lock:
            if not self.is_running:
                logger.warning("GameMonitor not running")
                return
            
            self.is_running = False
        
        # Wait for monitor thread to finish
        if self.monitor_thread and self.monitor_thread.is_alive():
            self.monitor_thread.join(timeout=2.0)
            
            if self.monitor_thread.is_alive():
                logger.warning("Monitor thread did not stop gracefully")
        
        self.monitor_thread = None
        logger.info("GameMonitor stopped")
    
    def _monitor_loop(self):
        """Main monitoring loop running in background thread."""
        logger.debug("Monitor loop started")
        
        while self.is_running:
            try:
                # Detect game window
                window = self.adapter.detect_game_window()
                
                if window is None:
                    # Game not running, continue polling
                    time.sleep(self.poll_interval)
                    continue
                
                # Check if it's the player's turn
                if self.adapter.detect_turn_event(window):
                    logger.info("Turn event detected")
                    self._on_turn_detected(window)
                
                # Sleep before next poll
                time.sleep(self.poll_interval)
                
            except Exception as e:
                # Log error but continue monitoring
                logger.error(f"Error in monitor loop: {e}", exc_info=True)
                time.sleep(self.poll_interval)
        
        logger.debug("Monitor loop exited")
    
    def _on_turn_detected(self, window):
        """
        Handles turn detection event.
        
        Args:
            window: Window handle where turn was detected
        """
        try:
            # Get capture region from adapter
            region = self.adapter.get_capture_region(window)
            logger.debug(f"Capture region: {region}")
            
            # Capture screenshot
            screenshot = self.capturer.capture(region)
            logger.info(f"Screenshot captured: {screenshot.width}x{screenshot.height}")
            
            # Send to LLM analyzer if available
            if self.analyzer:
                self.analyzer.analyze(screenshot, self.adapter)
                logger.debug("Screenshot sent to LLM analyzer")
            else:
                logger.warning("No LLM analyzer available, skipping analysis")
                
        except Exception as e:
            # Log error but continue monitoring
            logger.error(f"Error handling turn detection: {e}", exc_info=True)
