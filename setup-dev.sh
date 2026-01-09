#!/bin/bash
set -e

# PolyProfil Local Development Setup Script
# For Linux and macOS

echo "==================================="
echo "PolyProfil Development Setup"
echo "==================================="

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "Error: Docker is not installed. Please install Docker first."
    exit 1
fi

if ! command -v docker-compose &> /dev/null && ! docker compose version &> /dev/null; then
    echo "Error: Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

echo "✓ Docker and Docker Compose are installed"

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo "Creating .env file from template..."
    cat > .env << 'EOF'
# Database
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_DB=polyprofil
POSTGRES_PORT=5432

# Redis
REDIS_PORT=6379

# Backend
BACKEND_PORT=8000
DEBUG=true
ENVIRONMENT=development

# Frontend
FRONTEND_PORT=3001
NEXT_PUBLIC_API_URL=http://localhost:8000/api
EOF
    echo "✓ Created .env file"
else
    echo "✓ .env file already exists"
fi

# Create backend .env if it doesn't exist
if [ ! -f backend/.env ]; then
    echo "Creating backend/.env file..."
    cp backend/.env.example backend/.env
    echo "✓ Created backend/.env file"
else
    echo "✓ backend/.env file already exists"
fi

# Create frontend .env.local if it doesn't exist
if [ ! -f frontend/.env.local ]; then
    echo "Creating frontend/.env.local file..."
    cp frontend/.env.example frontend/.env.local
    echo "✓ Created frontend/.env.local file"
else
    echo "✓ frontend/.env.local file already exists"
fi

# Stop any running containers
echo "Stopping any running containers..."
docker-compose down 2>/dev/null || docker compose down 2>/dev/null || true

# Build and start containers
echo "Building and starting containers..."
if command -v docker-compose &> /dev/null; then
    docker-compose up -d --build
else
    docker compose up -d --build
fi

echo ""
echo "==================================="
echo "Setup complete!"
echo "==================================="
echo ""
echo "Services are now running:"
echo "  Frontend:  http://localhost:3001"
echo "  Backend:   http://localhost:8000"
echo "  API Docs:  http://localhost:8000/docs"
echo ""
echo "To view logs:"
echo "  docker-compose logs -f"
echo ""
echo "To stop services:"
echo "  docker-compose down"
echo ""
echo "To rebuild after code changes:"
echo "  docker-compose up -d --build"
echo ""
