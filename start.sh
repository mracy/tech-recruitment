#!/bin/bash
# Startup Script for Tech Recruitment Portal
# Builds Docker images, starts containers, and seeds database

set -e

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_DIR"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if .env exists
if [ ! -f ".env" ]; then
    log_error ".env file not found!"
    log_info "Please create .env file from .env.example"
    exit 1
fi

# Load environment variables
export $(grep -v '^#' .env | xargs)

log_info "Starting Tech Recruitment Portal..."

# Step 1: Generate SSL certificates
log_info "Generating SSL certificates..."
chmod +x docker/generate-ssl.sh
docker/generate-ssl.sh

# Step 2: Build Docker images
log_info "Building Docker images..."
docker-compose build --no-cache

# Step 3: Start database and redis first
log_info "Starting database and Redis..."
docker-compose up -d db redis

# Step 4: Wait for database to be healthy
log_info "Waiting for database to be healthy..."
max_attempts=30
attempt=0
while [ $attempt -lt $max_attempts ]; do
    if docker-compose exec -T db pg_isready -U "$POSTGRES_USER" -d "$POSTGRES_DB" >/dev/null 2>&1; then
        log_success "Database is ready!"
        break
    fi
    attempt=$((attempt + 1))
    log_info "Waiting for database... ($attempt/$max_attempts)"
    sleep 5
done

if [ $attempt -eq $max_attempts ]; then
    log_error "Database failed to become ready"
    exit 1
fi

# Step 5: Start Odoo
log_info "Starting Odoo..."
docker-compose up -d odoo

# Step 6: Wait for Odoo to be ready
log_info "Waiting for Odoo to be ready..."
max_attempts=60
attempt=0
while [ $attempt -lt $max_attempts ]; do
    if curl -s -f "http://localhost:${ODOO_HTTP_PORT}/web/health" >/dev/null 2>&1; then
        log_success "Odoo is ready!"
        break
    fi
    attempt=$((attempt + 1))
    log_info "Waiting for Odoo... ($attempt/$max_attempts)"
    sleep 5
done

if [ $attempt -eq $max_attempts ]; then
    log_error "Odoo failed to become ready"
    docker-compose logs odoo
    exit 1
fi

# Step 7: Start Nginx
log_info "Starting Nginx..."
docker-compose up -d nginx

# Step 8: Seed database with demo data
log_info "Seeding database with demo data..."
docker-compose exec -T odoo python3 /usr/src/odoo/docker/seed.py

if [ $? -eq 0 ]; then
    log_success "Database seeded successfully!"
else
    log_warning "Database seeding had issues, but continuing..."
fi

# Step 9: Show status
log_info "All services started!"
echo ""
echo "=========================================="
echo "  Tech Recruitment Portal - Running"
echo "=========================================="
echo ""
echo "Access URLs:"
echo "  Odoo (direct):     http://localhost:${ODOO_HTTP_PORT}"
echo "  Odoo (via Nginx):  http://localhost:${NGINX_HTTP_PORT}"
echo "  Odoo (HTTPS):      https://localhost:${NGINX_HTTPS_PORT}"
echo ""
echo "Database:"
echo "  Host: localhost"
echo "  Port: 5432"
echo "  Database: ${POSTGRES_DB}"
echo "  User: ${POSTGRES_USER}"
echo ""
echo "Default Login:"
echo "  Username: admin"
echo "  Password: ${ODOO_ADMIN_PASSWORD}"
echo ""
echo "To view logs: docker-compose logs -f"
echo "To stop: docker-compose down"
echo ""

# Show running containers
docker-compose ps