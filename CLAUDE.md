# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

CroissantLLM is a Python 3.12+ project for converting HuggingFace models to GGUF format using llama.cpp. The project uses `pyproject.toml` for dependency management and project configuration.

## Development Setup

### Installing Dependencies
This project uses `uv` for dependency management:
```bash
# Install dependencies
uv sync

# Clone llama.cpp (required for conversion)
git clone https://github.com/ggml-org/llama.cpp

# Install llama.cpp dependencies
uv pip install -r llama.cpp/requirements.txt
```

## Project Structure

```
CroissantLLM/
├── src/croissantllm/
│   ├── __init__.py
│   └── converter.py      # Main conversion module with CroissantConverter class
├── convert_model.py      # CLI script for model conversion
├── pyproject.toml       # Project configuration and dependencies
└── README.md           # User documentation
```

## Common Commands

### Run the converter
```bash
# Basic conversion
python convert_model.py

# With specific model
python convert_model.py --model-id "autre/modele"

# Verbose mode
python convert_model.py --verbose
```

## Development Guidelines

### Python Version
- This project requires Python 3.12 or higher
- Use modern Python features and type hints where appropriate

### Code Organization
When creating new modules:
- Follow Python package conventions with `__init__.py` files
- Use descriptive module and function names
- Implement proper error handling and logging

### Testing
When tests are added to the project:
- Place unit tests in `tests/` directory
- Use pytest as the testing framework (add to dependencies when needed)
- Run tests with: `pytest tests/`

## Project Dependencies

Main dependencies:
- `transformers` - HuggingFace model handling
- `sentencepiece` - Tokenization
- `huggingface-hub` - Model downloading
- `numpy` - Numerical operations

The project requires `llama.cpp` which must be cloned manually:
```bash
git clone https://github.com/ggml-org/llama.cpp
```

## Architecture Notes

The conversion process uses Python import instead of subprocess calls:
- `convert_to_gguf()` dynamically imports the llama.cpp conversion script
- No subprocess calls are used - everything runs in the same Python process
- Dependencies are checked via `importlib.util.find_spec()`