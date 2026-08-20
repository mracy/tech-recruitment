# Tech Recruitment Portal - Makefile
# Common development and deployment commands

.PHONY: help install dev build up down logs test clean backup restore

# Default target
help:
	@echo "Tech Recruitment Portal - Available Commands"
	@echo ""
	@echo "Development:"
	@echo "  make dev          - Start development environment"
	@echo "  make install      - Install Odoo and dependencies"
	@echo "  make build        - Build Docker images"
	@echo "  make up           - Start all services"
	@echo "  make down         - Stop all services"
	@echo "  make logs         - View service logs"
	@echo "  make shell        - Open Odoo shell"
	@echo "  make db-shell     - Open PostgreSQL shell"
	@echo ""
	@echo "Testing:"
	@echo "  make test         - Run unit tests"
	@echo "  make test-watch   - Run tests in watch mode"
	@echo "  make lint         - Run code linting"
	@echo ""
	@echo "Database:"
	@echo "  make backup       - Backup database"
	@echo "  make restore      - Restore database from backup"
	@echo "  make migrate      - Run migrations"
	@echo ""
	@echo "Maintenance:"
	@echo "  make clean        - Clean build artifacts"
	@echo "  make update       - Update addons and dependencies"
	@echo "  make generate-ssl - Generate SSL certificates"

# Development environment
dev: generate-ssl build up
	@echo "Development environment started!"
	@echo "Odoo: http://localhost:8069"
	@echo "Database: localhost:5432"
	@echo "Redis: localhost:6379"

install:
	pip install -r requirements.txt
	pre-commit install

build:
	docker-compose build --no-cache

up:
	docker-compose up -d

down:
	docker-compose down

logs:
	docker-compose logs -f

shell:
	docker-compose exec odoo bash

db-shell:
	docker-compose exec db psql -U odoo -d odoo

# Testing
test:
	docker-compose exec odoo odoo --test-enable -d odoo -i tech_recruitment --stop-after-init

test-watch:
	docker-compose exec odoo pytest --watch -xvs tests/

lint:
	docker-compose exec odoo flake8 --max-line-length=120 addons/tech_recruitment/
	docker-compose exec odoo pylint addons/tech_recruitment/

# Database
backup:
	@mkdir -p backups
	docker-compose exec db pg_dump -U odoo -d odoo --no-owner --no-privileges --clean --if-exists > backups/odoo_backup_$(date +%Y%m%d_%H%M%S).sql
	@echo "Backup saved to backups/"

restore:
	@read -p "Enter backup file name: " backup_file; \
	docker-compose exec -T db psql -U odoo -d odoo < backups/$$backup_file

migrate:
	docker-compose exec odoo odoo -d odoo -u tech_recruitment --stop-after-init

# Maintenance
clean:
	docker-compose down -v
	docker system prune -f
	rm -rf backups/*.sql
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true

update:
	docker-compose exec odoo odoo -d odoo -u all --stop-after-init
	docker-compose restart odoo

generate-ssl:
	@chmod +x docker/generate-ssl.sh
	@docker/generate-ssl.sh

# Production
prod-build:
	docker-compose -f docker-compose.yml -f docker-compose.prod.yml build

prod-up:
	docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d

prod-down:
	docker-compose -f docker-compose.yml -f docker-compose.prod.yml down

# Health check
health:
	@curl -f http://localhost:8069/web/health || echo "Health check failed"

# Module specific
install-module:
	docker-compose exec odoo odoo -d odoo -i tech_recruitment --stop-after-init

upgrade-module:
	docker-compose exec odoo odoo -d odoo -u tech_recruitment --stop-after-init

# Backup with compression
backup-compressed:
	@mkdir -p backups
	docker-compose exec db pg_dump -U odoo -d odoo --no-owner --no-privileges --clean --if-exists | gzip > backups/odoo_backup_$(date +%Y%m%d_%H%M%S).sql.gz
	@echo "Compressed backup saved to backups/"

# Restore compressed
restore-compressed:
	@read -p "Enter backup file name: " backup_file; \
	gunzip -c backups/$$backup_file | docker-compose exec -T db psql -U odoo -d odoo