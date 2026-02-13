"""Manual test for configuration dialog."""

import tkinter as tk
from src.config_dialog import ConfigDialog
from src.models import AppConfig

def test_config_dialog():
    """Test the configuration dialog manually."""
    root = tk.Tk()
    root.withdraw()  # Hide main window
    
    # Create test config
    test_config = AppConfig(
        llm_provider='openai',
        api_key='',
        active_adapter='Zynga Poker',
        display_position=(100, 100),
        display_timeout=30,
        poll_interval=0.1,
        log_level='INFO'
    )
    
    # Create dialog
    dialog = ConfigDialog(root)
    dialog.set_available_providers(['openai', 'claude', 'gemini'])
    dialog.set_available_adapters(['Zynga Poker', 'Test Game'])
    
    def on_save(config):
        print("Configuration saved:")
        print(f"  Provider: {config.llm_provider}")
        print(f"  API Key: {'*' * len(config.api_key) if config.api_key else '(empty)'}")
        print(f"  Adapter: {config.active_adapter}")
        print(f"  Position: {config.display_position}")
        print(f"  Timeout: {config.display_timeout}s")
    
    dialog.set_save_callback(on_save)
    
    # Show dialog
    result = dialog.show(test_config, "test-api-key-12345")
    
    if result:
        print("\nDialog returned config:")
        print(f"  Provider: {result.llm_provider}")
        print(f"  API Key: {'*' * len(result.api_key) if result.api_key else '(empty)'}")
        print(f"  Adapter: {result.active_adapter}")
        print(f"  Position: {result.display_position}")
        print(f"  Timeout: {result.display_timeout}s")
    else:
        print("\nDialog was cancelled")
    
    root.destroy()

if __name__ == "__main__":
    test_config_dialog()
