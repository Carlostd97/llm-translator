.PHONY: help up down build logs bash all migrate-generate migrate-up migrate-down migrate-status migrate-history migrate-reset seed

# Default target
help:
	@echo "Available commands:"
	@echo "  make up              - Start the application with PostgreSQL"
	@echo "  make down            - Stop all containers"
	@echo "  make build           - Rebuild containers after dependency changes"
	@echo "  make logs            - View real-time logs"
	@echo "  make bash            - Access container shell"
	@echo "  make all             - Complete rebuild and restart"
	@echo ""
	@echo "Database commands:"
	@echo "  make migrate-generate message=\"description\" - Generate new migration"
	@echo "  make migrate-up      - Run migrations (upgrade to latest)"
	@echo "  make migrate-down    - Rollback last migration"
	@echo "  make migrate-status  - Check current migration status"
	@echo "  make migrate-history - Show migration history"
	@echo "  make migrate-reset   - Reset database (drop all tables and recreate)"
	@echo "  make seed            - Seed database with test data"

# Docker Development Commands
up:
	docker-compose up -d

down:
	docker-compose down

build:
	docker-compose build

logs:
	docker-compose logs -f

bash:
	docker-compose exec sql-to-pyspark-translator bash