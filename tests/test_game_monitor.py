"""Tests for Game Monitor component."""

import pytest
import time
import threading
from unittest.mock import Mock, MagicMock, patch
from PIL import Image

from src.game_monitor import GameMonitor
from src.interfaces import IGameAdapter
from src.models import Rectangle, GameState, ConfigOption
from src.screenshot_capturer import ScreenshotCapturer
from src.llm_analyzer import LLMAnalyzer


class MockGameAdapter(IGameAdapter):
    """Mock game adapter for testing."""
    
    def __init__(self):
        self.window_detected = True
        self.turn_detected = False
        self.detect_window_calls = 0
        self.detect_turn_calls = 0
        self.get_capture_region_calls = 0
        
    def get_game_name(self) -> str:
        return "Mock Game"
    
    def detect_game_window(self):
        self.detect_window_calls += 1
        return "mock_window" if self.window_detected else None
    
    def detect_turn_event(self, window) -> bool:
        self.detect_turn_calls += 1
        result = self.turn_detected
        # Reset after detection to avoid repeated triggers
        self.turn_detected = False
        return result
    
    def get_capture_region(self, window) -> Rectangle:
        self.get_capture_region_calls += 1
        return Rectangle(x=0, y=0, width=1280, height=720)
    
    def generate_llm_prompt(self, game_state: GameState) -> str:
        return "Mock prompt"
    
    def format_recommendation(self, llm_response: str) -> str:
        return "Mock recommendation"
    
    def get_configuration_schema(self):
        return {}


def test_init_with_adapter():
    """Test GameMonitor initialization with adapter."""
    adapter = MockGameAdapter()
    monitor = GameMonitor(adapter)
    
    assert monitor.adapter == adapter
    assert monitor.capturer is not None
    assert monitor.analyzer is None
    assert monitor.poll_interval == 0.1
    assert monitor.is_running is False
    assert monitor.monitor_thread is None


def test_init_with_custom_poll_interval():
    """Test GameMonitor initialization with custom poll interval."""
    adapter = MockGameAdapter()
    monitor = GameMonitor(adapter, poll_interval=0.5)
    
    assert monitor.poll_interval == 0.5


def test_init_with_capturer():
    """Test GameMonitor initialization with custom capturer."""
    adapter = MockGameAdapter()
    capturer = Mock(spec=ScreenshotCapturer)
    monitor = GameMonitor(adapter, capturer=capturer)
    
    assert monitor.capturer == capturer


def test_init_with_analyzer():
    """Test GameMonitor initialization with analyzer."""
    adapter = MockGameAdapter()
    analyzer = Mock(spec=LLMAnalyzer)
    monitor = GameMonitor(adapter, analyzer=analyzer)
    
    assert monitor.analyzer == analyzer


def test_set_analyzer():
    """Test setting analyzer after initialization."""
    adapter = MockGameAdapter()
    monitor = GameMonitor(adapter)
    analyzer = Mock(spec=LLMAnalyzer)
    
    monitor.set_analyzer(analyzer)
    assert monitor.analyzer == analyzer


def test_start_creates_thread():
    """Test that start creates and starts monitoring thread."""
    adapter = MockGameAdapter()
    monitor = GameMonitor(adapter)
    
    monitor.start()
    
    assert monitor.is_running is True
    assert monitor.monitor_thread is not None
    assert monitor.monitor_thread.is_alive()
    
    # Cleanup
    monitor.stop()


def test_start_when_already_running():
    """Test that start when already running does not create new thread."""
    adapter = MockGameAdapter()
    monitor = GameMonitor(adapter)
    
    monitor.start()
    first_thread = monitor.monitor_thread
    
    monitor.start()  # Try to start again
    
    assert monitor.monitor_thread == first_thread
    
    # Cleanup
    monitor.stop()


def test_stop_terminates_thread():
    """Test that stop terminates monitoring thread."""
    adapter = MockGameAdapter()
    monitor = GameMonitor(adapter)
    
    monitor.start()
    thread = monitor.monitor_thread
    time.sleep(0.2)  # Let thread run briefly
    
    monitor.stop()
    
    assert monitor.is_running is False
    # Thread should be stopped or stopping
    time.sleep(0.3)
    assert not thread.is_alive()


def test_stop_when_not_running():
    """Test that stop when not running does not cause errors."""
    adapter = MockGameAdapter()
    monitor = GameMonitor(adapter)
    
    # Should not raise exception
    monitor.stop()
    
    assert monitor.is_running is False


def test_monitor_loop_detects_window():
    """Test that monitor loop calls detect_game_window."""
    adapter = MockGameAdapter()
    monitor = GameMonitor(adapter, poll_interval=0.05)
    
    monitor.start()
    time.sleep(0.2)  # Let it poll a few times
    monitor.stop()
    
    assert adapter.detect_window_calls > 0


def test_monitor_loop_when_no_window():
    """Test that monitor loop continues when game window not found."""
    adapter = MockGameAdapter()
    adapter.window_detected = False
    monitor = GameMonitor(adapter, poll_interval=0.05)
    
    monitor.start()
    time.sleep(0.2)
    monitor.stop()
    
    # Should have called detect_window multiple times
    assert adapter.detect_window_calls > 0
    # Should not have called detect_turn since no window
    assert adapter.detect_turn_calls == 0


def test_monitor_loop_detects_turn_event():
    """Test that monitor loop detects turn events."""
    adapter = MockGameAdapter()
    adapter.turn_detected = True
    monitor = GameMonitor(adapter, poll_interval=0.05)
    
    monitor.start()
    time.sleep(0.2)
    monitor.stop()
    
    assert adapter.detect_turn_calls > 0


def test_monitor_loop_handles_exceptions():
    """Test that monitor loop continues after exceptions."""
    adapter = MockGameAdapter()
    
    # Make detect_game_window raise exception first time, then work
    call_count = [0]
    original_detect = adapter.detect_game_window
    
    def detect_with_error():
        call_count[0] += 1
        if call_count[0] == 1:
            raise Exception("Test exception")
        return original_detect()
    
    adapter.detect_game_window = detect_with_error
    
    monitor = GameMonitor(adapter, poll_interval=0.05)
    monitor.start()
    time.sleep(0.3)  # Give time for multiple polls
    monitor.stop()
    
    # Should have continued polling after exception
    assert call_count[0] > 1


def test_on_turn_detected_captures_screenshot():
    """Test that turn detection triggers screenshot capture."""
    adapter = MockGameAdapter()
    adapter.turn_detected = True
    
    # Mock capturer
    mock_capturer = Mock(spec=ScreenshotCapturer)
    mock_image = Image.new('RGB', (1280, 720))
    mock_capturer.capture.return_value = mock_image
    
    monitor = GameMonitor(adapter, capturer=mock_capturer, poll_interval=0.05)
    
    monitor.start()
    time.sleep(0.2)
    monitor.stop()
    
    # Should have captured screenshot
    assert mock_capturer.capture.called
    # Should have called get_capture_region
    assert adapter.get_capture_region_calls > 0


def test_on_turn_detected_sends_to_analyzer():
    """Test that turn detection sends screenshot to LLM analyzer."""
    adapter = MockGameAdapter()
    adapter.turn_detected = True
    
    # Mock capturer
    mock_capturer = Mock(spec=ScreenshotCapturer)
    mock_image = Image.new('RGB', (1280, 720))
    mock_capturer.capture.return_value = mock_image
    
    # Mock analyzer
    mock_analyzer = Mock(spec=LLMAnalyzer)
    
    monitor = GameMonitor(adapter, capturer=mock_capturer, analyzer=mock_analyzer, poll_interval=0.05)
    
    monitor.start()
    time.sleep(0.2)
    monitor.stop()
    
    # Should have called analyzer
    assert mock_analyzer.analyze.called
    # Check that it was called with image and adapter
    call_args = mock_analyzer.analyze.call_args
    assert call_args[0][0] == mock_image
    assert call_args[0][1] == adapter


def test_on_turn_detected_without_analyzer():
    """Test that turn detection works without analyzer (logs warning)."""
    adapter = MockGameAdapter()
    adapter.turn_detected = True
    
    # Mock capturer
    mock_capturer = Mock(spec=ScreenshotCapturer)
    mock_image = Image.new('RGB', (1280, 720))
    mock_capturer.capture.return_value = mock_image
    
    monitor = GameMonitor(adapter, capturer=mock_capturer, poll_interval=0.05)
    
    # Should not raise exception
    monitor.start()
    time.sleep(0.2)
    monitor.stop()
    
    assert mock_capturer.capture.called


def test_on_turn_detected_handles_capture_error():
    """Test that turn detection handles screenshot capture errors."""
    adapter = MockGameAdapter()
    adapter.turn_detected = True
    
    # Mock capturer that raises exception
    mock_capturer = Mock(spec=ScreenshotCapturer)
    mock_capturer.capture.side_effect = Exception("Capture failed")
    
    monitor = GameMonitor(adapter, capturer=mock_capturer, poll_interval=0.05)
    
    # Should not crash, should continue monitoring
    monitor.start()
    time.sleep(0.2)
    monitor.stop()
    
    # Should have attempted capture
    assert mock_capturer.capture.called


def test_on_turn_detected_handles_analyzer_error():
    """Test that turn detection handles analyzer errors."""
    adapter = MockGameAdapter()
    adapter.turn_detected = True
    
    # Mock capturer
    mock_capturer = Mock(spec=ScreenshotCapturer)
    mock_image = Image.new('RGB', (1280, 720))
    mock_capturer.capture.return_value = mock_image
    
    # Mock analyzer that raises exception
    mock_analyzer = Mock(spec=LLMAnalyzer)
    mock_analyzer.analyze.side_effect = Exception("Analysis failed")
    
    monitor = GameMonitor(adapter, capturer=mock_capturer, analyzer=mock_analyzer, poll_interval=0.05)
    
    # Should not crash, should continue monitoring
    monitor.start()
    time.sleep(0.2)
    monitor.stop()
    
    # Should have attempted analysis
    assert mock_analyzer.analyze.called


def test_full_turn_detection_flow():
    """Test complete flow from turn detection to analysis."""
    adapter = MockGameAdapter()
    
    # Mock capturer
    mock_capturer = Mock(spec=ScreenshotCapturer)
    mock_image = Image.new('RGB', (1280, 720))
    mock_capturer.capture.return_value = mock_image
    
    # Mock analyzer
    mock_analyzer = Mock(spec=LLMAnalyzer)
    
    monitor = GameMonitor(adapter, capturer=mock_capturer, analyzer=mock_analyzer, poll_interval=0.05)
    
    # Start monitoring
    monitor.start()
    time.sleep(0.1)
    
    # Trigger turn event
    adapter.turn_detected = True
    time.sleep(0.2)
    
    monitor.stop()
    
    # Verify complete flow
    assert adapter.detect_window_calls > 0
    assert adapter.detect_turn_calls > 0
    assert adapter.get_capture_region_calls > 0
    assert mock_capturer.capture.called
    assert mock_analyzer.analyze.called
