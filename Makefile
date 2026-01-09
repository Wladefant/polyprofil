.PHONY: help setup dev prod build stop clean logs test lint

help: ## Show this help message
	@echo "PolyProfil - Available Commands:"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-20s\033[0m %s\n", $$1, $$2}'

setup: ## Initial setup - create env files
	@echo "Setting up PolyProfil development environment..."
	@if [ ! -f .env ]; then cp .env.example .env; echo "Created .env"; fi
	@if [ ! -f backend/.env ]; then cp backend/.env.example backend/.env; echo "Created backend/.env"; fi
	@if [ ! -f frontend/.env.local ]; then cp frontend/.env.example frontend/.env.local; echo "Created frontend/.env.local"; fi
	@echo "Setup complete!"

dev: setup ## Start development environment
	docker-compose -f docker-compose.yml -f docker-compose.dev.yml up -d
	@echo "Development environment started!"
	@echo "Frontend: http://localhost:3001"
	@echo "Backend:  http://localhost:8000"
	@echo "API Docs: http://localhost:8000/docs"

prod: setup ## Start production environment
	docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d
	@echo "Production environment started!"

build: ## Build all Docker images
	docker-compose build

build-backend: ## Build backend Docker image
	docker-compose build backend

build-frontend: ## Build frontend Docker image
	docker-compose build frontend

start: ## Start all services
	docker-compose up -d

stop: ## Stop all services
	docker-compose down

restart: ## Restart all services
	docker-compose restart

clean: ## Remove all containers, volumes, and images
	docker-compose down -v --rmi all
	@echo "Cleaned up all containers, volumes, and images"

logs: ## View logs from all services
	docker-compose logs -f

logs-backend: ## View backend logs
	docker-compose logs -f backend

logs-frontend: ## View frontend logs
	docker-compose logs -f frontend

logs-db: ## View database logs
	docker-compose logs -f postgres

ps: ## List running containers
	docker-compose ps

shell-backend: ## Open shell in backend container
	docker-compose exec backend bash

shell-frontend: ## Open shell in frontend container
	docker-compose exec frontend sh

shell-db: ## Open PostgreSQL shell
	docker-compose exec postgres psql -U postgres -d polyprofil

test: ## Run all tests
	@echo "Running backend tests..."
	docker-compose exec backend pytest tests/ -v
	@echo "Backend tests complete!"

test-backend: ## Run backend tests
	docker-compose exec backend pytest tests/ -v --cov=app

test-frontend: ## Run frontend tests (build test)
	docker-compose exec frontend npm run build

lint: ## Run linting on all code
	@echo "Linting backend..."
	docker-compose exec backend ruff check app/
	@echo "Linting frontend..."
	docker-compose exec frontend npm run lint

lint-backend: ## Run backend linting
	docker-compose exec backend ruff check app/

lint-frontend: ## Run frontend linting
	docker-compose exec frontend npm run lint

migrate: ## Run database migrations
	docker-compose exec backend alembic upgrade head

migrate-create: ## Create new migration (use name=migration_name)
	docker-compose exec backend alembic revision --autogenerate -m "$(name)"

backup-db: ## Backup database to backup.sql
	docker-compose exec postgres pg_dump -U postgres polyprofil > backup.sql
	@echo "Database backed up to backup.sql"

restore-db: ## Restore database from backup.sql
	docker-compose exec -T postgres psql -U postgres polyprofil < backup.sql
	@echo "Database restored from backup.sql"

stats: ## Show container resource usage
	docker stats

health: ## Check health of all services
	@echo "Checking service health..."
	@docker-compose ps
	@echo ""
	@echo "Backend health:"
	@curl -s http://localhost:8000/health || echo "Backend not responding"
	@echo ""
	@echo "Frontend health:"
	@curl -s http://localhost:3001 > /dev/null && echo "Frontend is healthy" || echo "Frontend not responding"

update: ## Pull latest images
	docker-compose pull
	docker-compose up -d
	@echo "Services updated!"

prune: ## Remove unused Docker resources
	docker system prune -af --volumes
	@echo "Docker system pruned!"
