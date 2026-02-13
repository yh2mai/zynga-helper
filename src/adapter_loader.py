"""Adapter loader for dynamic game adapter discovery and loading."""

import os
import sys
import importlib
import importlib.util
import inspect
import logging
from pathlib import Path
from typing import List, Dict, Type, Optional
from src.interfaces import IGameAdapter


logger = logging.getLogger(__name__)


class AdapterValidationError(Exception):
    """Raised when an adapter fails validation."""
    pass


class AdapterLoader:
    """Loads and manages game adapters from the plugins directory."""
    
    def __init__(self, plugins_dir: Optional[str] = None):
        """
        Initialize the adapter loader.
        
        Args:
            plugins_dir: Path to plugins directory. Defaults to 'plugins' in project root.
        """
        if plugins_dir is None:
            # Default to plugins directory in project root
            project_root = Path(__file__).parent.parent
            self.plugins_dir = project_root / "plugins"
        else:
            self.plugins_dir = Path(plugins_dir)
        
        self._adapters: Dict[str, Type[IGameAdapter]] = {}
        self._loaded = False
        
        logger.info(f"AdapterLoader initialized with plugins directory: {self.plugins_dir}")
    
    def load_adapters(self) -> Dict[str, Type[IGameAdapter]]:
        """
        Scans plugins directory and loads all valid game adapters.
        
        Returns:
            Dictionary mapping game names to adapter classes.
            
        Raises:
            FileNotFoundError: If plugins directory doesn't exist.
        """
        if not self.plugins_dir.exists():
            error_msg = f"Plugins directory not found: {self.plugins_dir}"
            logger.error(error_msg)
            raise FileNotFoundError(error_msg)
        
        if not self.plugins_dir.is_dir():
            error_msg = f"Plugins path is not a directory: {self.plugins_dir}"
            logger.error(error_msg)
            raise NotADirectoryError(error_msg)
        
        logger.info(f"Scanning plugins directory: {self.plugins_dir}")
        
        # Clear previously loaded adapters
        self._adapters.clear()
        
        # Add plugins directory to Python path if not already there
        plugins_parent = str(self.plugins_dir.parent)
        if plugins_parent not in sys.path:
            sys.path.insert(0, plugins_parent)
        
        # Scan for Python files in plugins directory
        python_files = list(self.plugins_dir.glob("*.py"))
        logger.info(f"Found {len(python_files)} Python files in plugins directory")
        
        for py_file in python_files:
            # Skip __init__.py and private files
            if py_file.name.startswith("_"):
                logger.debug(f"Skipping {py_file.name}")
                continue
            
            try:
                self._load_adapter_from_file(py_file)
            except Exception as e:
                logger.warning(f"Failed to load adapter from {py_file.name}: {e}")
                continue
        
        self._loaded = True
        logger.info(f"Successfully loaded {len(self._adapters)} adapter(s)")
        
        return self._adapters.copy()
    
    def _load_adapter_from_file(self, file_path: Path) -> None:
        """
        Loads adapter classes from a Python file.
        
        Args:
            file_path: Path to the Python file to load.
        """
        module_name = f"plugins.{file_path.stem}"
        logger.debug(f"Loading module: {module_name}")
        
        try:
            # Import the module
            spec = importlib.util.spec_from_file_location(module_name, file_path)
            if spec is None or spec.loader is None:
                logger.warning(f"Could not load spec for {file_path}")
                return
            
            module = importlib.util.module_from_spec(spec)
            sys.modules[module_name] = module
            spec.loader.exec_module(module)
            
            # Find all classes that implement IGameAdapter
            for name, obj in inspect.getmembers(module, inspect.isclass):
                # Skip the interface itself
                if obj is IGameAdapter:
                    continue
                
                # Check if class implements IGameAdapter
                if issubclass(obj, IGameAdapter) and obj != IGameAdapter:
                    logger.debug(f"Found adapter class: {name}")
                    
                    try:
                        # Validate the adapter
                        self._validate_adapter(obj)
                        
                        # Instantiate to get game name
                        instance = obj()
                        game_name = instance.get_game_name()
                        
                        # Store the adapter class
                        self._adapters[game_name] = obj
                        logger.info(f"Loaded adapter: {game_name} from {file_path.name}")
                        
                    except AdapterValidationError as e:
                        logger.warning(f"Adapter validation failed for {name}: {e}")
                    except Exception as e:
                        logger.warning(f"Failed to instantiate adapter {name}: {e}")
        
        except Exception as e:
            logger.warning(f"Error loading module from {file_path}: {e}")
    
    def _validate_adapter(self, adapter_class: Type[IGameAdapter]) -> None:
        """
        Validates that an adapter class properly implements the IGameAdapter interface.
        
        Args:
            adapter_class: The adapter class to validate.
            
        Raises:
            AdapterValidationError: If validation fails.
        """
        required_methods = [
            'get_game_name',
            'detect_game_window',
            'detect_turn_event',
            'get_capture_region',
            'generate_llm_prompt',
            'format_recommendation',
            'get_configuration_schema'
        ]
        
        # Check that all required methods are implemented
        for method_name in required_methods:
            if not hasattr(adapter_class, method_name):
                raise AdapterValidationError(
                    f"Adapter missing required method: {method_name}"
                )
            
            method = getattr(adapter_class, method_name)
            if not callable(method):
                raise AdapterValidationError(
                    f"Adapter attribute {method_name} is not callable"
                )
        
        # Try to instantiate the adapter to ensure __init__ works
        try:
            instance = adapter_class()
        except Exception as e:
            raise AdapterValidationError(
                f"Failed to instantiate adapter: {e}"
            )
        
        # Verify get_game_name returns a non-empty string
        try:
            game_name = instance.get_game_name()
            if not isinstance(game_name, str) or not game_name.strip():
                raise AdapterValidationError(
                    "get_game_name() must return a non-empty string"
                )
        except Exception as e:
            raise AdapterValidationError(
                f"get_game_name() failed: {e}"
            )
        
        logger.debug(f"Adapter validation passed for {adapter_class.__name__}")
    
    def get_adapter(self, game_name: str) -> Optional[Type[IGameAdapter]]:
        """
        Gets an adapter class by game name.
        
        Args:
            game_name: Name of the game.
            
        Returns:
            Adapter class if found, None otherwise.
        """
        if not self._loaded:
            logger.warning("Adapters not loaded yet, calling load_adapters()")
            self.load_adapters()
        
        return self._adapters.get(game_name)
    
    def get_available_adapters(self) -> List[str]:
        """
        Gets list of available adapter names.
        
        Returns:
            List of game names for which adapters are available.
        """
        if not self._loaded:
            logger.warning("Adapters not loaded yet, calling load_adapters()")
            self.load_adapters()
        
        return list(self._adapters.keys())
    
    def reload_adapters(self) -> Dict[str, Type[IGameAdapter]]:
        """
        Reloads all adapters from the plugins directory.
        Useful for picking up newly added adapters without restarting.
        
        Returns:
            Dictionary mapping game names to adapter classes.
        """
        logger.info("Reloading adapters")
        
        # Remove previously loaded modules from sys.modules
        modules_to_remove = [
            name for name in sys.modules.keys()
            if name.startswith("plugins.") and not name.endswith("__init__")
        ]
        
        for module_name in modules_to_remove:
            logger.debug(f"Removing module from cache: {module_name}")
            del sys.modules[module_name]
        
        # Reload adapters
        return self.load_adapters()
