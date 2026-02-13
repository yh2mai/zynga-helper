"""Tests for CardGameHelper main application class."""

import pytest
from unittest.mock import Mock, patch, MagicMock
from src.card_game_helper import CardGameHelper
from src.interfaces import IGameAdapter
from src.models import Rectangle, GameState, ConfigOption


class MockAdapter(IGameAdapter):
    """Mock adapter for testing."""
    
    def get_game_name(self):
        return "Test Game"
    
    def detect_game_window(self):
        return None
    
    def detect_turn_event(self, window):
        return False
    
    def get_capture_region(self, window):
        return Rectangle(0, 0, 1280, 720)
    
    def generate_llm_prompt(self, game_state):
        return "Test prompt"
    
    def format_recommendation(self, llm_response):
        return "Test recommendation"
    
    def get_configuration_schema(self):
        return {}


@pytest.fixture
def mock_config_manager():
    """Mock ConfigManager for testing."""
    with patch('src.card_game_helper.ConfigManager') as mock:
        instance = mock.return_value
        instance.load_config.return_value = Mock(
            llm_provider='openai',
            api_key='',
            active_adapter='',
            display_position=(100, 100),
            display_timeout=30,
            poll_interval=0.1,
            log_level='INFO'
        )
        instance._get_default_config.return_value = Mock(
            llm_provider='openai',
            api_key='',
            active_adapter='',
            display_position=(100, 100),
            display_timeout=30,
            poll_interval=0.1,
            log_level='INFO'
        )
        instance.get_api_key.return_value = 'test-api-key'
        yield instance


@pytest.fixture
def mock_adapter_loader():
    """Mock AdapterLoader for testing."""
    with patch('src.card_game_helper.AdapterLoader') as mock:
        instance = mock.return_value
        instance.load_adapters.return_value = {'Test Game': MockAdapter}
        instance.get_adapter.return_value = MockAdapter
        instance.get_available_adapters.return_value = ['Test Game']
        yield instance


@pytest.fixture
def mock_logger():
    """Mock Logger for testing."""
    with patch('src.card_game_helper.Logger') as mock:
        yield mock.return_value


@pytest.fixture
def card_game_helper(mock_config_manager, mock_adapter_loader, mock_logger):
    """Create CardGameHelper instance with mocked dependencies."""
    with patch('src.card_game_helper.ScreenshotCapturer'), \
         patch('src.card_game_helper.DisplayManager'), \
         patch('src.card_game_helper.ErrorHandler'):
        helper = CardGameHelper()
        return helper


def test_card_game_helper_initialization(card_game_helper):
    """Test that CardGameHelper initializes all components."""
    assert card_game_helper is not None
    assert card_game_helper.config_manager is not None
    assert card_game_helper.adapter_loader is not None
    assert card_game_helper.capturer is not None
    assert card_game_helper.display_manager is not None
    assert card_game_helper.error_handler is not None
    assert card_game_helper.is_monitoring is False


def test_get_available_adapters(card_game_helper):
    """Test getting list of available adapters."""
    adapters = card_game_helper.get_available_adapters()
    assert isinstance(adapters, list)
    assert 'Test Game' in adapters


def test_load_adapter(card_game_helper):
    """Test loading a game adapter."""
    card_game_helper.load_adapter('Test Game')
    
    assert card_game_helper.current_adapter is not None
    assert card_game_helper.current_adapter_name == 'Test Game'
    assert card_game_helper.current_adapter.get_game_name() == 'Test Game'


def test_load_adapter_not_found(card_game_helper):
    """Test loading a non-existent adapter raises ValueError."""
    card_game_helper.adapter_loader.get_adapter.return_value = None
    
    with pytest.raises(ValueError, match="Adapter not found"):
        card_game_helper.load_adapter('NonExistent Game')


def test_get_current_adapter_name(card_game_helper):
    """Test getting current adapter name."""
    assert card_game_helper.get_current_adapter_name() is None
    
    card_game_helper.load_adapter('Test Game')
    assert card_game_helper.get_current_adapter_name() == 'Test Game'


def test_start_monitoring_without_adapter(card_game_helper):
    """Test that starting monitoring without adapter raises error."""
    with pytest.raises(RuntimeError, match="No game adapter loaded"):
        card_game_helper.start_monitoring()


def test_start_monitoring_without_api_key(card_game_helper):
    """Test that starting monitoring without API key raises error."""
    card_game_helper.load_adapter('Test Game')
    card_game_helper.config_manager.get_api_key.return_value = None
    
    with pytest.raises(RuntimeError, match="No API key configured"):
        card_game_helper.start_monitoring()


def test_start_monitoring_success(card_game_helper):
    """Test successful monitoring start."""
    with patch('src.card_game_helper.GameMonitor') as mock_monitor, \
         patch('src.card_game_helper.LLMAnalyzer') as mock_analyzer:
        
        card_game_helper.load_adapter('Test Game')
        card_game_helper.start_monitoring()
        
        assert card_game_helper.is_monitoring is True
        assert card_game_helper.llm_analyzer is not None
        assert card_game_helper.game_monitor is not None
        mock_monitor.return_value.start.assert_called_once()


def test_stop_monitoring(card_game_helper):
    """Test stopping monitoring."""
    with patch('src.card_game_helper.GameMonitor') as mock_monitor, \
         patch('src.card_game_helper.LLMAnalyzer') as mock_analyzer:
        
        card_game_helper.load_adapter('Test Game')
        card_game_helper.start_monitoring()
        
        assert card_game_helper.is_monitoring is True
        
        card_game_helper.stop_monitoring()
        
        assert card_game_helper.is_monitoring is False
        mock_monitor.return_value.stop.assert_called_once()


def test_stop_monitoring_when_not_running(card_game_helper):
    """Test stopping monitoring when not running doesn't raise error."""
    card_game_helper.stop_monitoring()  # Should not raise


def test_set_llm_provider_invalid(card_game_helper):
    """Test setting invalid LLM provider raises ValueError."""
    with pytest.raises(ValueError, match="Invalid provider"):
        card_game_helper.set_llm_provider('invalid_provider', 'test-key')


def test_set_llm_provider_valid(card_game_helper):
    """Test setting valid LLM provider."""
    card_game_helper.set_llm_provider('openai', 'test-api-key')
    
    assert card_game_helper.config.llm_provider == 'openai'
    card_game_helper.config_manager.set_api_key.assert_called_with('openai', 'test-api-key')


def test_reload_adapters(card_game_helper):
    """Test reloading adapters."""
    card_game_helper.adapter_loader.reload_adapters.return_value = {'Test Game': MockAdapter}
    
    card_game_helper.reload_adapters()
    
    card_game_helper.adapter_loader.reload_adapters.assert_called_once()


def test_shutdown(card_game_helper):
    """Test shutdown cleans up resources."""
    with patch('src.card_game_helper.GameMonitor') as mock_monitor, \
         patch('src.card_game_helper.LLMAnalyzer') as mock_analyzer:
        
        card_game_helper.load_adapter('Test Game')
        card_game_helper.start_monitoring()
        
        card_game_helper.shutdown()
        
        assert card_game_helper.is_monitoring is False
        card_game_helper.display_manager.destroy.assert_called_once()


def test_create_llm_provider_openai(card_game_helper):
    """Test creating OpenAI provider."""
    provider = card_game_helper._create_llm_provider('openai')
    from src.llm_provider import OpenAIProvider
    assert isinstance(provider, OpenAIProvider)


def test_create_llm_provider_claude(card_game_helper):
    """Test creating Claude provider."""
    provider = card_game_helper._create_llm_provider('claude')
    from src.llm_provider import ClaudeProvider
    assert isinstance(provider, ClaudeProvider)


def test_create_llm_provider_gemini(card_game_helper):
    """Test creating Gemini provider."""
    provider = card_game_helper._create_llm_provider('gemini')
    from src.llm_provider import GeminiProvider
    assert isinstance(provider, GeminiProvider)


def test_create_llm_provider_invalid(card_game_helper):
    """Test creating invalid provider raises ValueError."""
    with pytest.raises(ValueError, match="Unknown provider"):
        card_game_helper._create_llm_provider('invalid')


def test_on_recommendation_received(card_game_helper):
    """Test recommendation callback."""
    card_game_helper._on_recommendation_received("Test recommendation")
    card_game_helper.display_manager.show_recommendation.assert_called_with("Test recommendation")


def test_on_analysis_error(card_game_helper):
    """Test analysis error callback."""
    error = Exception("Test error")
    card_game_helper._on_analysis_error(error)
    # Should call error handler without raising
