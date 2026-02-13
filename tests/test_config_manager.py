"""Tests for ConfigManager."""

import pytest
import json
from pathlib import Path
from src.config_manager import ConfigManager, ConfigError
from src.models import AppConfig
from src.credential_manager import CredentialError


@pytest.fixture
def temp_config_path(tmp_path):
    """Provides a temporary config path for testing."""
    return tmp_path / "test_config.json"


@pytest.fixture
def config_manager(temp_config_path):
    """Provides a ConfigManager instance with temporary path."""
    return ConfigManager(config_path=temp_config_path)


def test_config_manager_initialization(temp_config_path):
    """Test ConfigManager initializes with correct path."""
    manager = ConfigManager(config_path=temp_config_path)
    assert manager.config_path == temp_config_path
    assert manager.credential_manager is not None


def test_config_manager_default_path():
    """Test ConfigManager uses default path when none provided."""
    manager = ConfigManager()
    expected_path = Path.home() / "AppData" / "Local" / "CardGameHelper" / "config.json"
    assert manager.config_path == expected_path


def test_load_config_returns_default_when_file_missing(config_manager):
    """Test load_config returns default config when file doesn't exist."""
    config = config_manager.load_config()
    
    assert isinstance(config, AppConfig)
    assert config.llm_provider == 'openai'
    assert config.active_adapter == 'zynga_poker'
    assert config.display_timeout == 30
    assert config.poll_interval == 0.1
    assert config.log_level == 'INFO'


def test_save_and_load_config(config_manager, temp_config_path):
    """Test saving and loading configuration."""
    # Create test config
    test_config = AppConfig(
        llm_provider='claude',
        api_key='',  # API keys not stored in JSON
        active_adapter='test_adapter',
        display_position=(200, 300),
        display_timeout=45,
        poll_interval=0.2,
        log_level='DEBUG'
    )
    
    # Save config
    config_manager.save_config(test_config)
    
    # Verify file exists
    assert temp_config_path.exists()
    
    # Load config
    loaded_config = config_manager.load_config()
    
    # Verify loaded values match
    assert loaded_config.llm_provider == 'claude'
    assert loaded_config.active_adapter == 'test_adapter'
    assert loaded_config.display_position == (200, 300)
    assert loaded_config.display_timeout == 45
    assert loaded_config.poll_interval == 0.2
    assert loaded_config.log_level == 'DEBUG'


def test_save_config_creates_directory(tmp_path):
    """Test save_config creates directory if it doesn't exist."""
    nested_path = tmp_path / "nested" / "dir" / "config.json"
    manager = ConfigManager(config_path=nested_path)
    
    config = AppConfig(
        llm_provider='openai',
        api_key='',
        active_adapter='test',
        display_position=(0, 0),
        display_timeout=30,
        poll_interval=0.1,
        log_level='INFO'
    )
    
    manager.save_config(config)
    
    assert nested_path.exists()
    assert nested_path.parent.exists()


def test_load_config_invalid_json(config_manager, temp_config_path):
    """Test load_config raises ConfigError for invalid JSON."""
    # Write invalid JSON
    temp_config_path.parent.mkdir(parents=True, exist_ok=True)
    with open(temp_config_path, 'w') as f:
        f.write("{ invalid json }")
    
    with pytest.raises(ConfigError) as exc_info:
        config_manager.load_config()
    
    assert "Invalid JSON" in str(exc_info.value)


def test_api_key_not_in_saved_json(config_manager, temp_config_path):
    """Test that API keys are not saved in JSON file."""
    config = AppConfig(
        llm_provider='openai',
        api_key='secret-key-123',
        active_adapter='test',
        display_position=(0, 0),
        display_timeout=30,
        poll_interval=0.1,
        log_level='INFO'
    )
    
    config_manager.save_config(config)
    
    # Read raw JSON
    with open(temp_config_path, 'r') as f:
        saved_data = json.load(f)
    
    # Verify api_key is not in saved data
    assert 'api_key' not in saved_data


def test_get_api_key_target_name_format(config_manager, monkeypatch):
    """Test get_api_key uses correct target name format."""
    called_with = []
    
    def mock_get_credential(target_name):
        called_with.append(target_name)
        return 'test-key'
    
    monkeypatch.setattr(
        config_manager.credential_manager,
        'get_credential',
        mock_get_credential
    )
    
    result = config_manager.get_api_key('openai')
    
    assert called_with == ['CardGameHelper_openai_APIKey']
    assert result == 'test-key'


def test_set_api_key_target_name_format(config_manager, monkeypatch):
    """Test set_api_key uses correct target name format."""
    called_with = []
    
    def mock_set_credential(target_name, credential):
        called_with.append((target_name, credential))
    
    monkeypatch.setattr(
        config_manager.credential_manager,
        'set_credential',
        mock_set_credential
    )
    
    config_manager.set_api_key('claude', 'my-api-key')
    
    assert called_with == [('CardGameHelper_claude_APIKey', 'my-api-key')]


def test_get_api_key_returns_none_when_not_found(config_manager, monkeypatch):
    """Test get_api_key returns None when credential not found."""
    monkeypatch.setattr(
        config_manager.credential_manager,
        'get_credential',
        lambda target_name: None
    )
    
    result = config_manager.get_api_key('nonexistent')
    assert result is None


def test_get_api_key_raises_config_error_on_credential_error(config_manager, monkeypatch):
    """Test get_api_key raises ConfigError when credential manager fails."""
    def mock_get_credential(target_name):
        raise CredentialError("Test error")
    
    monkeypatch.setattr(
        config_manager.credential_manager,
        'get_credential',
        mock_get_credential
    )
    
    with pytest.raises(ConfigError) as exc_info:
        config_manager.get_api_key('openai')
    
    assert "Failed to retrieve API key" in str(exc_info.value)


def test_set_api_key_raises_config_error_on_credential_error(config_manager, monkeypatch):
    """Test set_api_key raises ConfigError when credential manager fails."""
    def mock_set_credential(target_name, credential):
        raise CredentialError("Test error")
    
    monkeypatch.setattr(
        config_manager.credential_manager,
        'set_credential',
        mock_set_credential
    )
    
    with pytest.raises(ConfigError) as exc_info:
        config_manager.set_api_key('openai', 'test-key')
    
    assert "Failed to store API key" in str(exc_info.value)
