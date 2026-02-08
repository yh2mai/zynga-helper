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

## Usage

### Running the Application

```bash
# Run the main application (currently shows available components)
python main.py

# Enable debug logging
python main.py --debug
```

### Testing Components

The application includes test modes for the implemented components:

```bash
# Test screenshot capture functionality
python main.py --test-screenshot

# Test credential manager functionality
python main.py --test-credentials
```

**Note:** The full application is still under development. Currently implemented:
- Screenshot Capturer (Windows API integration)
- Credential Manager (Windows Credential Manager wrapper)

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
