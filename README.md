# Card Game Helper

AI-powered card game assistant for Windows that provides real-time move recommendations.

## Features

- Automatic turn detection for supported card games
- AI-powered move recommendations using LLM vision APIs
- Non-intrusive overlay display
- Modular plugin architecture for easy game support extension
- Support for multiple LLM providers (OpenAI, Claude, Gemini)

## Project Structure

```
card-game-helper/
├── src/                    # Core application code
│   ├── models.py          # Data models
│   ├── interfaces.py      # Core interfaces
│   └── logging_config.py  # Logging configuration
├── tests/                  # Test suite
│   ├── conftest.py        # Pytest configuration
│   └── ...                # Test files
├── plugins/                # Game adapter plugins
│   └── README.md          # Plugin development guide
├── requirements.txt        # Python dependencies
└── setup.py               # Package configuration
```

## Installation

1. Install Python 3.9 or higher
2. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

## Development

### Running Tests

```bash
pytest tests/
```

### Running Property-Based Tests

```bash
pytest tests/ -m property_test
```

## Supported Games

- Zynga Poker (default adapter included)
- Additional games can be added via plugins

## License

MIT License
