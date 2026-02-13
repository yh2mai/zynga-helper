"""Tests for the AdapterLoader class."""

import pytest
import tempfile
import shutil
from pathlib import Path
from src.adapter_loader import AdapterLoader, AdapterValidationError
from src.interfaces import IGameAdapter
from src.models import Rectangle, GameState, ConfigOption


class TestAdapterLoader:
    """Test suite for AdapterLoader."""
    
    @pytest.fixture
    def temp_plugins_dir(self):
        """Creates a temporary plugins directory for testing."""
        temp_dir = tempfile.mkdtemp()
        yield Path(temp_dir)
        shutil.rmtree(temp_dir)
    
    @pytest.fixture
    def valid_adapter_code(self):
        """Returns code for a valid test adapter."""
        return '''
from src.interfaces import IGameAdapter
from src.models import Rectangle, GameState, ConfigOption
from typing import Dict, Optional, Any

class TestGameAdapter(IGameAdapter):
    """Test game adapter."""
    
    def get_game_name(self) -> str:
        return "Test Game"
    
    def detect_game_window(self) -> Optional[Any]:
        return None
    
    def detect_turn_event(self, window: Any) -> bool:
        return False
    
    def get_capture_region(self, window: Any) -> Rectangle:
        return Rectangle(0, 0, 1280, 720)
    
    def generate_llm_prompt(self, game_state: GameState) -> str:
        return "Test prompt"
    
    def format_recommendation(self, llm_response: str) -> str:
        return "Test recommendation"
    
    def get_configuration_schema(self) -> Dict[str, ConfigOption]:
        return {}
'''
    
    @pytest.fixture
    def invalid_adapter_missing_method(self):
        """Returns code for an adapter missing a required method."""
        return '''
from src.interfaces import IGameAdapter
from src.models import Rectangle, GameState, ConfigOption
from typing import Dict, Optional, Any

class InvalidAdapter(IGameAdapter):
    """Invalid adapter missing methods."""
    
    def get_game_name(self) -> str:
        return "Invalid Game"
    
    def detect_game_window(self) -> Optional[Any]:
        return None
    
    # Missing other required methods
'''
    
    def test_adapter_loader_initialization(self, temp_plugins_dir):
        """Test AdapterLoader initialization."""
        loader = AdapterLoader(str(temp_plugins_dir))
        assert loader.plugins_dir == temp_plugins_dir
        assert loader._loaded is False
        assert len(loader._adapters) == 0
    
    def test_adapter_loader_default_plugins_dir(self):
        """Test AdapterLoader uses default plugins directory."""
        loader = AdapterLoader()
        assert loader.plugins_dir.name == "plugins"
        assert loader.plugins_dir.exists()
    
    def test_load_adapters_nonexistent_directory(self):
        """Test load_adapters raises error for nonexistent directory."""
        loader = AdapterLoader("/nonexistent/path")
        
        with pytest.raises(FileNotFoundError):
            loader.load_adapters()
    
    def test_load_adapters_empty_directory(self, temp_plugins_dir):
        """Test load_adapters with empty directory."""
        loader = AdapterLoader(str(temp_plugins_dir))
        adapters = loader.load_adapters()
        
        assert isinstance(adapters, dict)
        assert len(adapters) == 0
        assert loader._loaded is True
    
    def test_load_valid_adapter(self, temp_plugins_dir, valid_adapter_code):
        """Test loading a valid adapter."""
        # Create adapter file
        adapter_file = temp_plugins_dir / "test_adapter.py"
        adapter_file.write_text(valid_adapter_code)
        
        loader = AdapterLoader(str(temp_plugins_dir))
        adapters = loader.load_adapters()
        
        assert len(adapters) == 1
        assert "Test Game" in adapters
        assert issubclass(adapters["Test Game"], IGameAdapter)
    
    def test_load_multiple_adapters(self, temp_plugins_dir, valid_adapter_code):
        """Test loading multiple adapters."""
        # Create first adapter
        adapter1_file = temp_plugins_dir / "adapter1.py"
        adapter1_file.write_text(valid_adapter_code)
        
        # Create second adapter with different name
        adapter2_code = valid_adapter_code.replace("Test Game", "Another Game")
        adapter2_code = adapter2_code.replace("TestGameAdapter", "AnotherGameAdapter")
        adapter2_file = temp_plugins_dir / "adapter2.py"
        adapter2_file.write_text(adapter2_code)
        
        loader = AdapterLoader(str(temp_plugins_dir))
        adapters = loader.load_adapters()
        
        assert len(adapters) == 2
        assert "Test Game" in adapters
        assert "Another Game" in adapters
    
    def test_skip_init_file(self, temp_plugins_dir, valid_adapter_code):
        """Test that __init__.py is skipped."""
        # Create __init__.py
        init_file = temp_plugins_dir / "__init__.py"
        init_file.write_text("# Init file")
        
        # Create valid adapter
        adapter_file = temp_plugins_dir / "test_adapter.py"
        adapter_file.write_text(valid_adapter_code)
        
        loader = AdapterLoader(str(temp_plugins_dir))
        adapters = loader.load_adapters()
        
        # Should only load the valid adapter, not __init__.py
        assert len(adapters) == 1
        assert "Test Game" in adapters
    
    def test_skip_private_files(self, temp_plugins_dir, valid_adapter_code):
        """Test that private files (starting with _) are skipped."""
        # Create private file
        private_file = temp_plugins_dir / "_private_adapter.py"
        private_file.write_text(valid_adapter_code)
        
        loader = AdapterLoader(str(temp_plugins_dir))
        adapters = loader.load_adapters()
        
        # Should not load private files
        assert len(adapters) == 0
    
    def test_invalid_adapter_missing_methods(self, temp_plugins_dir, invalid_adapter_missing_method):
        """Test that invalid adapters are rejected."""
        adapter_file = temp_plugins_dir / "invalid_adapter.py"
        adapter_file.write_text(invalid_adapter_missing_method)
        
        loader = AdapterLoader(str(temp_plugins_dir))
        adapters = loader.load_adapters()
        
        # Invalid adapter should not be loaded
        assert len(adapters) == 0
    
    def test_get_adapter_by_name(self, temp_plugins_dir, valid_adapter_code):
        """Test getting an adapter by game name."""
        adapter_file = temp_plugins_dir / "test_adapter.py"
        adapter_file.write_text(valid_adapter_code)
        
        loader = AdapterLoader(str(temp_plugins_dir))
        loader.load_adapters()
        
        adapter_class = loader.get_adapter("Test Game")
        assert adapter_class is not None
        assert issubclass(adapter_class, IGameAdapter)
        
        # Test instantiation
        instance = adapter_class()
        assert instance.get_game_name() == "Test Game"
    
    def test_get_adapter_not_found(self, temp_plugins_dir):
        """Test getting a non-existent adapter."""
        loader = AdapterLoader(str(temp_plugins_dir))
        loader.load_adapters()
        
        adapter_class = loader.get_adapter("Nonexistent Game")
        assert adapter_class is None
    
    def test_get_available_adapters(self, temp_plugins_dir, valid_adapter_code):
        """Test getting list of available adapters."""
        # Create two adapters
        adapter1_file = temp_plugins_dir / "adapter1.py"
        adapter1_file.write_text(valid_adapter_code)
        
        adapter2_code = valid_adapter_code.replace("Test Game", "Another Game")
        adapter2_code = adapter2_code.replace("TestGameAdapter", "AnotherGameAdapter")
        adapter2_file = temp_plugins_dir / "adapter2.py"
        adapter2_file.write_text(adapter2_code)
        
        loader = AdapterLoader(str(temp_plugins_dir))
        loader.load_adapters()
        
        available = loader.get_available_adapters()
        assert len(available) == 2
        assert "Test Game" in available
        assert "Another Game" in available
    
    def test_reload_adapters(self, temp_plugins_dir, valid_adapter_code):
        """Test reloading adapters."""
        # Initial load with one adapter
        adapter1_file = temp_plugins_dir / "adapter1.py"
        adapter1_file.write_text(valid_adapter_code)
        
        loader = AdapterLoader(str(temp_plugins_dir))
        adapters = loader.load_adapters()
        assert len(adapters) == 1
        
        # Add another adapter
        adapter2_code = valid_adapter_code.replace("Test Game", "New Game")
        adapter2_code = adapter2_code.replace("TestGameAdapter", "NewGameAdapter")
        adapter2_file = temp_plugins_dir / "adapter2.py"
        adapter2_file.write_text(adapter2_code)
        
        # Reload
        adapters = loader.reload_adapters()
        assert len(adapters) == 2
        assert "Test Game" in adapters
        assert "New Game" in adapters
    
    def test_validate_adapter_success(self, temp_plugins_dir, valid_adapter_code):
        """Test adapter validation with valid adapter."""
        adapter_file = temp_plugins_dir / "test_adapter.py"
        adapter_file.write_text(valid_adapter_code)
        
        loader = AdapterLoader(str(temp_plugins_dir))
        adapters = loader.load_adapters()
        
        # If validation passed, adapter should be loaded
        assert len(adapters) == 1
    
    def test_adapter_with_syntax_error(self, temp_plugins_dir):
        """Test handling of adapter file with syntax error."""
        adapter_file = temp_plugins_dir / "broken_adapter.py"
        adapter_file.write_text("this is not valid python code !!!")
        
        loader = AdapterLoader(str(temp_plugins_dir))
        # Should not raise exception, just skip the broken file
        adapters = loader.load_adapters()
        assert len(adapters) == 0
    
    def test_load_real_zynga_poker_adapter(self):
        """Test loading the actual Zynga Poker adapter from plugins directory."""
        loader = AdapterLoader()
        adapters = loader.load_adapters()
        
        # Should find at least the Zynga Poker adapter
        assert len(adapters) >= 1
        assert "Zynga Poker" in adapters
        
        # Verify it's a valid adapter
        zynga_adapter = adapters["Zynga Poker"]
        assert issubclass(zynga_adapter, IGameAdapter)
        
        # Test instantiation
        instance = zynga_adapter()
        assert instance.get_game_name() == "Zynga Poker"
    
    def test_get_adapter_auto_loads(self, temp_plugins_dir, valid_adapter_code):
        """Test that get_adapter auto-loads if not loaded yet."""
        adapter_file = temp_plugins_dir / "test_adapter.py"
        adapter_file.write_text(valid_adapter_code)
        
        loader = AdapterLoader(str(temp_plugins_dir))
        # Don't call load_adapters() explicitly
        
        adapter_class = loader.get_adapter("Test Game")
        assert adapter_class is not None
        assert loader._loaded is True
    
    def test_get_available_adapters_auto_loads(self, temp_plugins_dir, valid_adapter_code):
        """Test that get_available_adapters auto-loads if not loaded yet."""
        adapter_file = temp_plugins_dir / "test_adapter.py"
        adapter_file.write_text(valid_adapter_code)
        
        loader = AdapterLoader(str(temp_plugins_dir))
        # Don't call load_adapters() explicitly
        
        available = loader.get_available_adapters()
        assert len(available) == 1
        assert loader._loaded is True
