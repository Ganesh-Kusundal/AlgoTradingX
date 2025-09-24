#!/bin/bash
set -e

echo "Installing development dependencies in existing .venv..."

# Activate the virtual environment
source .venv/bin/activate

# Upgrade pip
python -m pip install --upgrade pip

# Install the package in development mode with dev dependencies
pip install -e ".[dev]"

echo "Development dependencies installed successfully!"
echo "Run 'source .venv/bin/activate' to activate the virtual environment"