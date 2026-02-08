# Game Adapter Plugins

This directory contains game-specific adapter implementations.

## Creating a New Adapter

To create a new game adapter:

1. Create a new Python file in this directory (e.g., `my_game_adapter.py`)
2. Implement the `IGameAdapter` interface from `src.interfaces`
3. The adapter will be automatically discovered and loaded by the application

## Example Structure

```python
from src.interfaces import IGameAdapter
from src.models import Rectangle, GameState, ConfigOption
from typing import Dict, Optional, Any

class MyGameAdapter(IGameAdapter):
    def get_game_name(self) -> str:
        return "My Game"
    
    # Implement other required methods...
```

## Default Adapters

- `zynga_poker_adapter.py` - Zynga Poker support (included by default)
