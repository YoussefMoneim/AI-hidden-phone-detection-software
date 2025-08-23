# AI Camera Detection SaaS Platform - Development Makefile

.PHONY: help install setup run test clean lint format docs

# Default target
help:
	@echo "AI Camera Detection SaaS Platform - Development Commands"
	@echo "======================================================"
	@echo ""
	@echo "Setup Commands:"
	@echo "  setup      - Set up development environment"
	@echo "  install    - Install dependencies"
	@echo "  init-db    - Initialize database"
	@echo ""
	@echo "Development Commands:"
	@echo "  run        - Start the application"
	@echo "  run-dev    - Start in development mode with reload"
	@echo "  test       - Run tests"
	@echo "  lint       - Run linting"
	@echo "  format     - Format code"
	@echo ""
	@echo "Utility Commands:"
	@echo "  clean      - Clean up temporary files"
	@echo "  docs       - Generate documentation"
	@echo "  logs       - View application logs"

# Setup commands
setup:
	@echo "🚀 Setting up development environment..."
	python scripts/setup_dev.py

install:
	@echo "📦 Installing dependencies..."
	pip install -r requirements.txt

init-db:
	@echo "🗄️  Initializing database..."
	python scripts/init_database.py

# Development commands
run:
	@echo "🚀 Starting application..."
	python run.py

run-dev:
	@echo "🚀 Starting application in development mode..."
	uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload

test:
	@echo "🧪 Running tests..."
	python -m pytest tests/ -v

lint:
	@echo "🔍 Running linting..."
	flake8 src/ tests/ --max-line-length=100 --ignore=E501,W503
	mypy src/ --ignore-missing-imports

format:
	@echo "🎨 Formatting code..."
	black src/ tests/ --line-length=100

# Utility commands
clean:
	@echo "🧹 Cleaning up..."
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	rm -rf .pytest_cache/
	rm -rf .mypy_cache/

docs:
	@echo "📚 Generating documentation..."
	# Add documentation generation commands here

logs:
	@echo "📋 Viewing logs..."
	tail -f logs/app.log 2>/dev/null || echo "No log file found"

# Database commands
db-migrate:
	@echo "🔄 Running database migrations..."
	alembic upgrade head

db-revision:
	@echo "📝 Creating new migration..."
	@read -p "Enter migration message: " message; \
	alembic revision --autogenerate -m "$$message"

# Model training commands
train-model:
	@echo "🤖 Training custom model..."
	python scripts/train_enhanced_kaggle.py

process-data:
	@echo "📊 Processing dataset..."
	python scripts/process_kaggle_dataset.py

# Docker commands (if using Docker)
docker-build:
	@echo "🐳 Building Docker image..."
	docker build -t ai-camera-detection .

docker-run:
	@echo "🐳 Running Docker container..."
	docker run -p 8000:8000 ai-camera-detection

# Production commands
prod-install:
	@echo "🚀 Installing for production..."
	pip install -r requirements.txt --no-dev

prod-run:
	@echo "🚀 Starting production server..."
	uvicorn src.main:app --host 0.0.0.0 --port 8000 --workers 4 