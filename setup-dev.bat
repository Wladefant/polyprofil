@echo off
REM PolyProfil Local Development Setup Script
REM For Windows

echo ===================================
echo PolyProfil Development Setup
echo ===================================

REM Check if Docker is installed
docker --version >nul 2>&1
if errorlevel 1 (
    echo Error: Docker is not installed. Please install Docker Desktop first.
    exit /b 1
)

docker-compose --version >nul 2>&1
if errorlevel 1 (
    docker compose version >nul 2>&1
    if errorlevel 1 (
        echo Error: Docker Compose is not installed. Please install Docker Compose first.
        exit /b 1
    )
)

echo [OK] Docker and Docker Compose are installed

REM Create .env file if it doesn't exist
if not exist .env (
    echo Creating .env file from template...
    (
        echo # Database
        echo POSTGRES_USER=postgres
        echo POSTGRES_PASSWORD=postgres
        echo POSTGRES_DB=polyprofil
        echo POSTGRES_PORT=5432
        echo.
        echo # Redis
        echo REDIS_PORT=6379
        echo.
        echo # Backend
        echo BACKEND_PORT=8000
        echo DEBUG=true
        echo ENVIRONMENT=development
        echo.
        echo # Frontend
        echo FRONTEND_PORT=3001
        echo NEXT_PUBLIC_API_URL=http://localhost:8000/api
    ) > .env
    echo [OK] Created .env file
) else (
    echo [OK] .env file already exists
)

REM Create backend .env if it doesn't exist
if not exist backend\.env (
    echo Creating backend\.env file...
    copy backend\.env.example backend\.env >nul
    echo [OK] Created backend\.env file
) else (
    echo [OK] backend\.env file already exists
)

REM Create frontend .env.local if it doesn't exist
if not exist frontend\.env.local (
    echo Creating frontend\.env.local file...
    copy frontend\.env.example frontend\.env.local >nul
    echo [OK] Created frontend\.env.local file
) else (
    echo [OK] frontend\.env.local file already exists
)

REM Stop any running containers
echo Stopping any running containers...
docker-compose down 2>nul
docker compose down 2>nul

REM Build and start containers
echo Building and starting containers...
docker-compose --version >nul 2>&1
if errorlevel 1 (
    docker compose up -d --build
) else (
    docker-compose up -d --build
)

echo.
echo ===================================
echo Setup complete!
echo ===================================
echo.
echo Services are now running:
echo   Frontend:  http://localhost:3001
echo   Backend:   http://localhost:8000
echo   API Docs:  http://localhost:8000/docs
echo.
echo To view logs:
echo   docker-compose logs -f
echo.
echo To stop services:
echo   docker-compose down
echo.
echo To rebuild after code changes:
echo   docker-compose up -d --build
echo.

pause
