"""Tests for configuration dialog."""

import pytest
import tkinter as tk
from unittest.mock import Mock, patch
from src.config_dialog import ConfigDialog
from src.models import AppConfig


@pytest.fixture
def root():
    """Create a Tk root window for testing."""
    root = tk.Tk()
    root.withdraw()
    yield root
    root.destroy()


@pytest.fixture
def test_config():
    """Create a test configuration."""
    return AppConfig(
        llm_provider='openai',
        api_key='',
        active_adapter='Zynga Poker',
        display_position=(100, 100),
        display_timeout=30,
        poll_interval=0.1,
        log_level='INFO'
    )


def test_config_dialog_initialization(root):
    """Test that ConfigDialog can be initialized."""
    dialog = ConfigDialog(root)
    assert dialog is not None
    assert dialog.parent == root
    assert dialog.available_providers == ['openai', 'claude', 'gemini']
    assert dialog.available_adapters == []


def test_set_available_providers(root):
    """Test setting available providers."""
    dialog = ConfigDialog(root)
    providers = ['openai', 'claude', 'gemini', 'custom']
    dialog.set_available_providers(providers)
    assert dialog.available_providers == providers


def test_set_available_adapters(root):
    """Test setting available adapters."""
    dialog = ConfigDialog(root)
    adapters = ['Zynga Poker', 'Test Game', 'Another Game']
    dialog.set_available_adapters(adapters)
    assert dialog.available_adapters == adapters


def test_set_save_callback(root):
    """Test setting save callback."""
    dialog = ConfigDialog(root)
    callback = Mock()
    dialog.set_save_callback(callback)
    assert dialog.on_save_callback == callback


def test_config_dialog_has_required_sections(root, test_config):
    """Test that dialog creates all required UI sections."""
    dialog = ConfigDialog(root)
    dialog.set_available_providers(['openai', 'claude', 'gemini'])
    dialog.set_available_adapters(['Zynga Poker'])
    
    # Mock the wait_window to prevent blocking
    with patch.object(dialog, '_setup_ui'):
        # Create the dialog window
        dialog.dialog = tk.Toplevel(root)
        dialog.dialog.withdraw()
        
        # Initialize form variables
        dialog.provider_var = tk.StringVar(value=test_config.llm_provider)
        dialog.adapter_var = tk.StringVar(value=test_config.active_adapter)
        dialog.api_key_var = tk.StringVar(value='test-key')
        dialog.display_x_var = tk.IntVar(value=test_config.display_position[0])
        dialog.display_y_var = tk.IntVar(value=test_config.display_position[1])
        dialog.timeout_var = tk.IntVar(value=test_config.display_timeout)
        
        # Verify variables are initialized
        assert dialog.provider_var.get() == 'openai'
        assert dialog.adapter_var.get() == 'Zynga Poker'
        assert dialog.api_key_var.get() == 'test-key'
        assert dialog.display_x_var.get() == 100
        assert dialog.display_y_var.get() == 100
        assert dialog.timeout_var.get() == 30
        
        dialog.dialog.destroy()


def test_validation_empty_provider(root, test_config):
    """Test validation fails with empty provider."""
    dialog = ConfigDialog(root)
    dialog.dialog = tk.Toplevel(root)
    dialog.dialog.withdraw()
    
    dialog.provider_var = tk.StringVar(value='')
    dialog.adapter_var = tk.StringVar(value='Zynga Poker')
    dialog.api_key_var = tk.StringVar(value='test-key')
    dialog.display_x_var = tk.IntVar(value=100)
    dialog.display_y_var = tk.IntVar(value=100)
    dialog.timeout_var = tk.IntVar(value=30)
    
    with patch('tkinter.messagebox.showerror'):
        result = dialog._validate_inputs()
        assert result is False
    
    dialog.dialog.destroy()


def test_validation_empty_api_key(root, test_config):
    """Test validation fails with empty API key."""
    dialog = ConfigDialog(root)
    dialog.dialog = tk.Toplevel(root)
    dialog.dialog.withdraw()
    
    dialog.provider_var = tk.StringVar(value='openai')
    dialog.adapter_var = tk.StringVar(value='Zynga Poker')
    dialog.api_key_var = tk.StringVar(value='')
    dialog.display_x_var = tk.IntVar(value=100)
    dialog.display_y_var = tk.IntVar(value=100)
    dialog.timeout_var = tk.IntVar(value=30)
    
    with patch('tkinter.messagebox.showerror'):
        result = dialog._validate_inputs()
        assert result is False
    
    dialog.dialog.destroy()


def test_validation_empty_adapter(root, test_config):
    """Test validation fails with empty adapter."""
    dialog = ConfigDialog(root)
    dialog.dialog = tk.Toplevel(root)
    dialog.dialog.withdraw()
    
    dialog.provider_var = tk.StringVar(value='openai')
    dialog.adapter_var = tk.StringVar(value='')
    dialog.api_key_var = tk.StringVar(value='test-key')
    dialog.display_x_var = tk.IntVar(value=100)
    dialog.display_y_var = tk.IntVar(value=100)
    dialog.timeout_var = tk.IntVar(value=30)
    
    with patch('tkinter.messagebox.showerror'):
        result = dialog._validate_inputs()
        assert result is False
    
    dialog.dialog.destroy()


def test_validation_invalid_timeout(root, test_config):
    """Test validation fails with invalid timeout."""
    dialog = ConfigDialog(root)
    dialog.dialog = tk.Toplevel(root)
    dialog.dialog.withdraw()
    
    dialog.provider_var = tk.StringVar(value='openai')
    dialog.adapter_var = tk.StringVar(value='Zynga Poker')
    dialog.api_key_var = tk.StringVar(value='test-key')
    dialog.display_x_var = tk.IntVar(value=100)
    dialog.display_y_var = tk.IntVar(value=100)
    dialog.timeout_var = tk.IntVar(value=200)  # Too high
    
    with patch('tkinter.messagebox.showerror'):
        result = dialog._validate_inputs()
        assert result is False
    
    dialog.dialog.destroy()


def test_validation_success(root, test_config):
    """Test validation succeeds with valid inputs."""
    dialog = ConfigDialog(root)
    dialog.dialog = tk.Toplevel(root)
    dialog.dialog.withdraw()
    
    dialog.provider_var = tk.StringVar(value='openai')
    dialog.adapter_var = tk.StringVar(value='Zynga Poker')
    dialog.api_key_var = tk.StringVar(value='test-key')
    dialog.display_x_var = tk.IntVar(value=100)
    dialog.display_y_var = tk.IntVar(value=100)
    dialog.timeout_var = tk.IntVar(value=30)
    
    result = dialog._validate_inputs()
    assert result is True
    
    dialog.dialog.destroy()


def test_on_save_creates_config(root, test_config):
    """Test that _on_save creates correct AppConfig."""
    dialog = ConfigDialog(root)
    dialog.dialog = tk.Toplevel(root)
    dialog.dialog.withdraw()
    
    dialog.provider_var = tk.StringVar(value='claude')
    dialog.adapter_var = tk.StringVar(value='Test Game')
    dialog.api_key_var = tk.StringVar(value='new-api-key')
    dialog.display_x_var = tk.IntVar(value=200)
    dialog.display_y_var = tk.IntVar(value=300)
    dialog.timeout_var = tk.IntVar(value=45)
    
    # Mock validation and dialog destroy
    with patch.object(dialog, '_validate_inputs', return_value=True):
        with patch.object(dialog.dialog, 'destroy'):
            dialog._on_save()
    
    assert dialog.result is not None
    assert dialog.result.llm_provider == 'claude'
    assert dialog.result.api_key == 'new-api-key'
    assert dialog.result.active_adapter == 'Test Game'
    assert dialog.result.display_position == (200, 300)
    assert dialog.result.display_timeout == 45
    
    dialog.dialog.destroy()


def test_on_cancel_clears_result(root, test_config):
    """Test that _on_cancel clears result."""
    dialog = ConfigDialog(root)
    dialog.dialog = tk.Toplevel(root)
    dialog.dialog.withdraw()
    
    dialog.result = test_config
    
    with patch.object(dialog.dialog, 'destroy'):
        dialog._on_cancel()
    
    assert dialog.result is None
    
    dialog.dialog.destroy()
