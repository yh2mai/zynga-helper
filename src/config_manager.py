"""Configuration Manager for Card Game Helper."""

import json
from pathlib import Path
from typing import Optional
from src.models import AppConfig
from src.credential_manager import WindowsCredentialManager, CredentialError


class ConfigManager:
    """Manages application configuration and secure credential storage."""
    
    def __init__(self, config_path: Optional[Path] = None):
        """
        Initialize ConfigManager with config path setup.
        
        Args:
            config_path: Optional custom path for config file.
                        Defaults to %LOCALAPPDATA%/CardGameHelper/config.json
        """
        if config_path is None:
            # Default to user's local app data directory
            self.config_path = Path.home() / "AppData" / "Local" / "CardGameHelper" / "config.json"
        else:
            self.config_path = config_path
        
        # Ensure config directory exists
        self.config_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Initialize credential manager for secure API key storage
        self.credential_manager = WindowsCredentialManager()
    
    def load_config(self) -> AppConfig:
        """
        Loads configuration from JSON file.
        
        Returns:
            AppConfig object with loaded configuration
            
        Raises:
            ConfigError: If config file is invalid or cannot be read
        """
        try:
            if not self.config_path.exists():
                # Return default configuration if file doesn't exist
                return self._get_default_config()
            
            with open(self.config_path, 'r', encoding='utf-8') as f:
                config_data = json.load(f)
            
            # API key is stored securely, not in JSON
            # We'll set it to empty string here; use get_api_key() to retrieve
            config_data['api_key'] = ''
            
            # Convert display_position from list to tuple (JSON serialization converts tuples to lists)
            if 'display_position' in config_data and isinstance(config_data['display_position'], list):
                config_data['display_position'] = tuple(config_data['display_position'])
            
            # Create AppConfig from loaded data
            return AppConfig(**config_data)
            
        except json.JSONDecodeError as e:
            raise ConfigError(f"Invalid JSON in config file: {e}")
        except Exception as e:
            raise ConfigError(f"Failed to load config: {e}")
    
    def save_config(self, config: AppConfig) -> None:
        """
        Saves configuration to JSON file.
        
        Args:
            config: AppConfig object to save
            
        Raises:
            ConfigError: If config cannot be saved
        """
        try:
            # Ensure directory exists
            self.config_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Convert config to dict, excluding api_key (stored securely)
            config_dict = {
                'llm_provider': config.llm_provider,
                'active_adapter': config.active_adapter,
                'display_position': config.display_position,
                'display_timeout': config.display_timeout,
                'poll_interval': config.poll_interval,
                'log_level': config.log_level
            }
            
            # Write to file with pretty formatting
            with open(self.config_path, 'w', encoding='utf-8') as f:
                json.dump(config_dict, f, indent=2)
                
        except Exception as e:
            raise ConfigError(f"Failed to save config: {e}")
    
    def get_api_key(self, provider: str) -> Optional[str]:
        """
        Retrieves API key from secure storage (Windows Credential Manager).
        
        Args:
            provider: LLM provider name (e.g., 'openai', 'claude', 'gemini')
            
        Returns:
            API key string, or None if not found
            
        Raises:
            ConfigError: If credential retrieval fails
        """
        try:
            target_name = f"CardGameHelper_{provider}_APIKey"
            return self.credential_manager.get_credential(target_name)
        except CredentialError as e:
            raise ConfigError(f"Failed to retrieve API key for {provider}: {e}")
    
    def set_api_key(self, provider: str, api_key: str) -> None:
        """
        Stores API key securely in Windows Credential Manager.
        
        Args:
            provider: LLM provider name (e.g., 'openai', 'claude', 'gemini')
            api_key: API key to store
            
        Raises:
            ConfigError: If credential storage fails
        """
        try:
            target_name = f"CardGameHelper_{provider}_APIKey"
            self.credential_manager.set_credential(target_name, api_key)
        except CredentialError as e:
            raise ConfigError(f"Failed to store API key for {provider}: {e}")
    
    def _get_default_config(self) -> AppConfig:
        """
        Returns default configuration.
        
        Returns:
            AppConfig with default values
        """
        return AppConfig(
            llm_provider='openai',
            api_key='',  # API keys stored securely, not in config
            active_adapter='zynga_poker',
            display_position=(100, 100),
            display_timeout=30,
            poll_interval=0.1,
            log_level='INFO'
        )


class ConfigError(Exception):
    """Raised when configuration operations fail."""
    pass
