"""Tests for LLM Analyzer component."""

import pytest
import time
from unittest.mock import Mock, MagicMock
from PIL import Image
from datetime import datetime

from src.llm_analyzer import LLMAnalyzer
from src.llm_provider import LLMProvider, APIError
from src.interfaces import IGameAdapter
from src.models import GameState, Rectangle, ConfigOption


class MockLLMProvider(LLMProvider):
    """Mock LLM provider for testing."""
    
    def __init__(self, response: str = "Test response", fail_times: int = 0):
        self.response = response
        self.fail_times = fail_times
        self.call_count = 0
    
    def send_request(self, image: Image.Image, prompt: str, api_key: str) -> str:
        """Mock send_request that can simulate failures."""
        self.call_count += 1
        
        if self.call_count <= self.fail_times:
            raise APIError(f"Mock API error (attempt {self.call_count})")
        
        return self.response


class MockGameAdapter(IGameAdapter):
    """Mock game adapter for testing."""
    
    def get_game_name(self) -> str:
        return "Test Game"
    
    def detect_game_window(self):
        return None
    
    def detect_turn_event(self, window) -> bool:
        return False
    
    def get_capture_region(self, window) -> Rectangle:
        return Rectangle(0, 0, 1280, 720)
    
    def generate_llm_prompt(self, game_state: GameState) -> str:
        return "Test prompt"
    
    def format_recommendation(self, llm_response: str) -> str:
        return f"Formatted: {llm_response}"
    
    def get_configuration_schema(self):
        return {}


def create_test_image():
    """Create a simple test image."""
    return Image.new('RGB', (1280, 720), color='blue')


class TestLLMAnalyzer:
    """Test suite for LLMAnalyzer class."""
    
    def test_init(self):
        """Test LLMAnalyzer initialization."""
        provider = MockLLMProvider()
        analyzer = LLMAnalyzer(provider, "test-api-key")
        
        assert analyzer.provider == provider
        assert analyzer.api_key == "test-api-key"
        assert analyzer.thread_pool is not None
        assert analyzer.completion_callback is None
        assert analyzer.error_callback is None
    
    def test_init_with_custom_workers(self):
        """Test LLMAnalyzer initialization with custom worker count."""
        provider = MockLLMProvider()
        analyzer = LLMAnalyzer(provider, "test-api-key", max_workers=2)
        
        assert analyzer.thread_pool._max_workers == 2
    
    def test_set_completion_callback(self):
        """Test setting completion callback."""
        provider = MockLLMProvider()
        analyzer = LLMAnalyzer(provider, "test-api-key")
        
        callback = Mock()
        analyzer.set_completion_callback(callback)
        
        assert analyzer.completion_callback == callback
    
    def test_set_error_callback(self):
        """Test setting error callback."""
        provider = MockLLMProvider()
        analyzer = LLMAnalyzer(provider, "test-api-key")
        
        callback = Mock()
        analyzer.set_error_callback(callback)
        
        assert analyzer.error_callback == callback
    
    def test_analyze_sync_success(self):
        """Test synchronous analysis with successful response."""
        provider = MockLLMProvider(response="FOLD")
        analyzer = LLMAnalyzer(provider, "test-api-key")
        adapter = MockGameAdapter()
        
        screenshot = create_test_image()
        game_state = GameState(
            screenshot=screenshot,
            timestamp=datetime.now(),
            window_handle=None,
            metadata={}
        )
        
        result = analyzer._analyze_sync(screenshot, adapter, game_state)
        
        assert result == "Formatted: FOLD"
        assert provider.call_count == 1
    
    def test_analyze_sync_retry_success(self):
        """Test synchronous analysis with retry logic - eventual success."""
        # Fail first 2 times, succeed on 3rd
        provider = MockLLMProvider(response="CALL", fail_times=2)
        analyzer = LLMAnalyzer(provider, "test-api-key")
        adapter = MockGameAdapter()
        
        screenshot = create_test_image()
        game_state = GameState(
            screenshot=screenshot,
            timestamp=datetime.now(),
            window_handle=None,
            metadata={}
        )
        
        result = analyzer._analyze_sync(screenshot, adapter, game_state)
        
        assert result == "Formatted: CALL"
        assert provider.call_count == 3  # Failed twice, succeeded on third
    
    def test_analyze_sync_all_retries_fail(self):
        """Test synchronous analysis when all retries fail."""
        # Fail all 3 attempts
        provider = MockLLMProvider(fail_times=3)
        analyzer = LLMAnalyzer(provider, "test-api-key")
        adapter = MockGameAdapter()
        
        screenshot = create_test_image()
        game_state = GameState(
            screenshot=screenshot,
            timestamp=datetime.now(),
            window_handle=None,
            metadata={}
        )
        
        with pytest.raises(APIError):
            analyzer._analyze_sync(screenshot, adapter, game_state)
        
        assert provider.call_count == 3  # All 3 attempts made
    
    def test_analyze_async(self):
        """Test asynchronous analysis."""
        provider = MockLLMProvider(response="RAISE")
        analyzer = LLMAnalyzer(provider, "test-api-key")
        adapter = MockGameAdapter()
        
        # Set up callback to capture result
        result_holder = []
        def callback(recommendation):
            result_holder.append(recommendation)
        
        analyzer.set_completion_callback(callback)
        
        screenshot = create_test_image()
        analyzer.analyze(screenshot, adapter)
        
        # Wait for async operation to complete
        analyzer.shutdown(wait=True)
        
        assert len(result_holder) == 1
        assert result_holder[0] == "Formatted: RAISE"
    
    def test_analyze_async_error_callback(self):
        """Test asynchronous analysis with error callback."""
        provider = MockLLMProvider(fail_times=3)  # Fail all attempts
        analyzer = LLMAnalyzer(provider, "test-api-key")
        adapter = MockGameAdapter()
        
        # Set up error callback to capture exception
        error_holder = []
        def error_callback(exception):
            error_holder.append(exception)
        
        analyzer.set_error_callback(error_callback)
        
        screenshot = create_test_image()
        analyzer.analyze(screenshot, adapter)
        
        # Wait for async operation to complete
        analyzer.shutdown(wait=True)
        
        assert len(error_holder) == 1
        assert isinstance(error_holder[0], APIError)
    
    def test_shutdown(self):
        """Test thread pool shutdown."""
        provider = MockLLMProvider()
        analyzer = LLMAnalyzer(provider, "test-api-key")
        
        analyzer.shutdown(wait=True)
        
        # Thread pool should be shut down
        assert analyzer.thread_pool._shutdown
    
    def test_exponential_backoff_timing(self):
        """Test that exponential backoff is applied correctly."""
        provider = MockLLMProvider(response="SUCCESS", fail_times=2)
        analyzer = LLMAnalyzer(provider, "test-api-key")
        adapter = MockGameAdapter()
        
        screenshot = create_test_image()
        game_state = GameState(
            screenshot=screenshot,
            timestamp=datetime.now(),
            window_handle=None,
            metadata={}
        )
        
        start_time = time.time()
        result = analyzer._analyze_sync(screenshot, adapter, game_state)
        elapsed_time = time.time() - start_time
        
        # Should have waited: 1s (after 1st failure) + 2s (after 2nd failure) = 3s minimum
        assert elapsed_time >= 3.0
        assert result == "Formatted: SUCCESS"
        assert provider.call_count == 3
