# PolyProfil Deployment Guide

This guide covers deployment strategies for PolyProfil in different environments.

## Table of Contents

- [Prerequisites](#prerequisites)
- [Local Development](#local-development)
- [Docker Deployment](#docker-deployment)
- [Production Deployment](#production-deployment)
- [Environment Variables](#environment-variables)
- [Health Checks](#health-checks)
- [Monitoring](#monitoring)
- [Troubleshooting](#troubleshooting)

## Prerequisites

### Required Software

- **Docker**: 20.10+ and Docker Compose v2.0+
- **Git**: For version control
- **Node.js**: 20+ (for local frontend development)
- **Python**: 3.11+ (for local backend development)

### Optional Tools

- **kubectl**: For Kubernetes deployments
- **nginx**: For reverse proxy in production
- **certbot**: For SSL certificate management

## Local Development

### Quick Start

1. **Clone the repository**:
   ```bash
   git clone https://github.com/yourusername/polyprofil.git
   cd polyprofil
   ```

2. **Run the setup script**:

   **Linux/macOS**:
   ```bash
   ./setup-dev.sh
   ```

   **Windows**:
   ```cmd
   setup-dev.bat
   ```

3. **Access the application**:
   - Frontend: http://localhost:3001
   - Backend API: http://localhost:8000
   - API Documentation: http://localhost:8000/docs

### Manual Setup

If you prefer manual setup:

1. **Create environment files**:
   ```bash
   cp .env.example .env
   cp backend/.env.example backend/.env
   cp frontend/.env.example frontend/.env.local
   ```

2. **Start services**:
   ```bash
   docker-compose up -d
   ```

3. **View logs**:
   ```bash
   docker-compose logs -f
   ```

4. **Stop services**:
   ```bash
   docker-compose down
   ```

## Docker Deployment

### Development Mode

Uses hot-reload and development configurations:

```bash
docker-compose -f docker-compose.yml -f docker-compose.dev.yml up -d
```

### Production Mode

Uses optimized builds and production configurations:

```bash
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d
```

### Building Images

Build images locally:

```bash
# Build all services
docker-compose build

# Build specific service
docker-compose build backend
docker-compose build frontend
```

### Using Pre-built Images

Pull from GitHub Container Registry:

```bash
docker pull ghcr.io/yourusername/polyprofil/backend:latest
docker pull ghcr.io/yourusername/polyprofil/frontend:latest
```

## Production Deployment

### Architecture

```
Internet
    |
    v
[Nginx Reverse Proxy] (Port 80/443)
    |
    +-- /api/* --> [Backend Service] (Multiple replicas)
    |                   |
    |                   +-- [PostgreSQL Database]
    |                   +-- [Redis Cache]
    |
    +-- /* --> [Frontend Service] (Multiple replicas)
```

### Step 1: Prepare Environment

1. **Create production environment file**:
   ```bash
   cp .env.example .env
   ```

2. **Configure production values**:
   ```bash
   # Edit .env with production values
   POSTGRES_PASSWORD=<strong-password>
   SECRET_KEY=<random-secret-key>
   CORS_ORIGINS=["https://yourdomain.com"]
   NEXT_PUBLIC_API_URL=https://yourdomain.com/api
   ```

### Step 2: SSL/TLS Certificates

For HTTPS support:

1. **Using Let's Encrypt**:
   ```bash
   # Install certbot
   sudo apt-get install certbot

   # Generate certificates
   sudo certbot certonly --standalone -d yourdomain.com

   # Copy certificates to nginx/ssl/
   sudo cp /etc/letsencrypt/live/yourdomain.com/fullchain.pem nginx/ssl/certificate.crt
   sudo cp /etc/letsencrypt/live/yourdomain.com/privkey.pem nginx/ssl/private.key
   ```

2. **Update nginx.conf** to enable HTTPS (uncomment HTTPS server block)

### Step 3: Deploy

1. **Pull latest images**:
   ```bash
   docker-compose -f docker-compose.yml -f docker-compose.prod.yml pull
   ```

2. **Start services**:
   ```bash
   docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d
   ```

3. **Verify health**:
   ```bash
   curl http://localhost/health
   curl http://localhost:8000/health
   ```

### Step 4: Database Migrations

Run database migrations:

```bash
docker-compose exec backend alembic upgrade head
```

## Environment Variables

### Critical Variables

| Variable | Description | Example |
|----------|-------------|---------|
| `POSTGRES_PASSWORD` | Database password | `change-me-in-production` |
| `SECRET_KEY` | Application secret key | `random-secret-key-here` |
| `CORS_ORIGINS` | Allowed origins | `["https://yourdomain.com"]` |
| `NEXT_PUBLIC_API_URL` | Frontend API URL | `https://yourdomain.com/api` |

### Optional Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DEBUG` | Enable debug mode | `false` |
| `ENVIRONMENT` | Environment name | `production` |
| `POLYMARKET_API_KEY` | Polymarket API key | - |
| `REDIS_PASSWORD` | Redis password | - |

## Health Checks

### Endpoints

- **Nginx**: `GET /health` - Returns "healthy"
- **Backend**: `GET /health` - Returns API health status
- **Frontend**: `GET /` - Returns 200 if running

### Monitoring Health

```bash
# Check all services
docker-compose ps

# Check specific service health
docker inspect --format='{{json .State.Health}}' polyprofil-backend
docker inspect --format='{{json .State.Health}}' polyprofil-frontend
docker inspect --format='{{json .State.Health}}' polyprofil-postgres
```

## Resource Limits

Default resource allocations:

| Service | CPU Limit | Memory Limit | CPU Reserved | Memory Reserved |
|---------|-----------|--------------|--------------|-----------------|
| PostgreSQL | 1 core | 512MB | 0.5 core | 256MB |
| Redis | 0.5 core | 256MB | 0.25 core | 128MB |
| Backend | 1 core | 1GB | 0.5 core | 512MB |
| Frontend | 0.5 core | 512MB | 0.25 core | 256MB |

Adjust in `docker-compose.yml` under `deploy.resources`.

## Backup and Recovery

### Database Backup

1. **Create backup**:
   ```bash
   docker-compose exec postgres pg_dump -U postgres polyprofil > backup.sql
   ```

2. **Restore backup**:
   ```bash
   docker-compose exec -T postgres psql -U postgres polyprofil < backup.sql
   ```

### Volume Backup

```bash
# Backup PostgreSQL data
docker run --rm -v polyprofil-postgres-data:/data -v $(pwd):/backup \
  alpine tar czf /backup/postgres-backup.tar.gz /data

# Backup Redis data
docker run --rm -v polyprofil-redis-data:/data -v $(pwd):/backup \
  alpine tar czf /backup/redis-backup.tar.gz /data
```

## Monitoring

### Logs

1. **View all logs**:
   ```bash
   docker-compose logs -f
   ```

2. **View specific service**:
   ```bash
   docker-compose logs -f backend
   docker-compose logs -f frontend
   ```

3. **Log rotation** is configured in `docker-compose.prod.yml`:
   - Max size: 50MB per file
   - Max files: 5

### Metrics

Monitor container metrics:

```bash
# Real-time stats
docker stats

# Specific container
docker stats polyprofil-backend
```

## CI/CD Pipeline

### GitHub Actions

The project includes automated CI/CD in `.github/workflows/ci.yml`:

1. **On Pull Request**:
   - Run backend tests
   - Run frontend tests
   - Security scanning

2. **On Push to Main**:
   - Build Docker images
   - Push to GitHub Container Registry
   - Run vulnerability scanning

## Scaling

### Horizontal Scaling

Scale services up or down:

```bash
# Scale backend to 3 replicas
docker-compose up -d --scale backend=3

# Scale frontend to 2 replicas
docker-compose up -d --scale frontend=2
```

## Troubleshooting

### Common Issues

**1. Container fails to start**

```bash
# Check logs
docker-compose logs backend

# Check health
docker inspect polyprofil-backend
```

**2. Database connection errors**

```bash
# Verify database is running
docker-compose ps postgres

# Check database logs
docker-compose logs postgres
```

**3. Frontend cannot connect to backend**

```bash
# Verify network
docker network ls
docker network inspect polyprofil-network

# Check environment variables
docker-compose exec frontend env | grep API_URL
```

**4. Out of memory errors**

```bash
# Check resource usage
docker stats

# Increase limits in docker-compose.yml
```

### Reset Everything

Complete reset (WARNING: destroys all data):

```bash
# Stop and remove everything
docker-compose down -v

# Remove images
docker-compose down --rmi all

# Start fresh
docker-compose up -d --build
```

## Security Best Practices

1. **Use strong passwords** for all services
2. **Enable HTTPS** in production
3. **Keep secrets in environment variables**, never in code
4. **Regularly update** base images and dependencies
5. **Run security scans** (included in CI/CD pipeline)
6. **Limit exposed ports** in production
7. **Use non-root users** in containers (already configured)
8. **Enable firewall** rules for production servers

## Support

For issues or questions:
- Check GitHub Issues
- Review logs: `docker-compose logs -f`
- Consult README.md for general documentation
