# AlgoTrading System - Production-Ready Makefile

.PHONY: help setup install test lint typecheck clean docs demos scripts

# Default target
help:
	@echo "🚀 AlgoTrading System - Available Commands:"
	@echo ""
	@echo "📦 Setup & Installation:"
	@echo "  setup     - Setup development environment"
	@echo "  install   - Install production dependencies"
	@echo "  install-dev - Install development dependencies"
	@echo ""
	@echo "🧪 Testing & Quality:"
	@echo "  test      - Run all tests"
	@echo "  test-fast - Run tests with fail-fast"
	@echo "  test-cov  - Run tests with coverage"
	@echo "  lint      - Run code linting (ruff + black)"
	@echo "  typecheck - Run type checking (mypy)"
	@echo ""
	@echo "📚 Documentation & Examples:"
	@echo "  docs      - Generate documentation"
	@echo "  demos     - Run demo scripts"
	@echo "  scripts   - Run utility scripts"
	@echo ""
	@echo "🧹 Maintenance:"
	@echo "  clean     - Clean cache and temporary files"
	@echo "  clean-all - Clean everything including data"
	@echo ""

# Setup development environment
setup:
	@echo "🔧 Setting up development environment..."
	@python -m venv .venv
	@source .venv/bin/activate && pip install --upgrade pip
	@source .venv/bin/activate && pip install -r requirements.txt
	@source .venv/bin/activate && pip install -r requirements-dev.txt
	@echo "✅ Development environment ready!"

# Install production dependencies
install:
	@echo "📦 Installing production dependencies..."
	@pip install -r requirements.txt
	@echo "✅ Production dependencies installed!"

# Install development dependencies
install-dev:
	@echo "🛠️ Installing development dependencies..."
	@pip install -r requirements-dev.txt
	@echo "✅ Development dependencies installed!"

# Run all tests
test:
	@echo "🧪 Running test suite..."
	@source .venv/bin/activate && pytest tests/ -v
	@echo "✅ Tests completed!"

# Run tests with fail-fast
test-fast:
	@echo "⚡ Running tests with fail-fast..."
	@source .venv/bin/activate && pytest tests/ -v --maxfail=1 --disable-warnings
	@echo "✅ Tests completed!"

# Run tests with coverage
test-cov:
	@echo "📊 Running tests with coverage..."
	@source .venv/bin/activate && pytest tests/ --cov=src --cov-report=html --cov-report=term
	@echo "✅ Coverage report generated in htmlcov/"

# Run linting
lint:
	@echo "🔍 Running code linting..."
	@source .venv/bin/activate && ruff check src/ tests/
	@source .venv/bin/activate && black --check src/ tests/
	@echo "✅ Linting completed!"

# Run type checking
typecheck:
	@echo "🔬 Running type checks..."
	@source .venv/bin/activate && mypy src/
	@echo "✅ Type checks completed!"

# Generate documentation
docs:
	@echo "📚 Documentation is available in docs/ directory"
	@echo "📖 Main documentation: docs/README.md"
	@echo "🏗️ Architecture: docs/architecture/"
	@echo "👥 User guides: docs/user_guides/"

# Run demo scripts
demos:
	@echo "🎯 Available demos in demos/ directory:"
	@ls -la demos/
	@echo "📖 See demos/README.md for usage instructions"

# Run utility scripts
scripts:
	@echo "🔧 Available scripts in scripts/ directory:"
	@ls -la scripts/
	@echo "📖 See scripts/README.md for usage instructions"

# Clean cache and temporary files
clean:
	@echo "🧹 Cleaning cache and temporary files..."
	@find . -name "*.pyc" -delete
	@find . -name "__pycache__" -type d -exec rm -rf {} + 2>/dev/null || true
	@find . -name "*.pyo" -delete
	@find . -name ".pytest_cache" -type d -exec rm -rf {} + 2>/dev/null || true
	@find . -name ".mypy_cache" -type d -exec rm -rf {} + 2>/dev/null || true
	@find . -name ".ruff_cache" -type d -exec rm -rf {} + 2>/dev/null || true
	@rm -rf htmlcov/
	@echo "✅ Cleanup completed!"

# Clean everything including data (use with caution)
clean-all: clean
	@echo "⚠️  Cleaning all data and reports..."
	@rm -rf data/*.db data/*.duckdb data/temp/
	@rm -rf reports/temp/
	@echo "✅ Deep cleanup completed!"
