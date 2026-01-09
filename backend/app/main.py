"""PolyProfil API - Main Application

Performance Optimizations Applied:
- GZip compression middleware for response compression
- Request timing middleware for performance monitoring
- Optimized middleware order for efficiency
"""
from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from contextlib import asynccontextmanager
import structlog
import time

from app.core.config import get_settings
from app.core.redis import close_redis
from app.services.polymarket_client import close_polymarket_client
from app.api.routes import profiles_router, reports_router

settings = get_settings()

# Configure structured logging
structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
        structlog.processors.JSONRenderer()
    ],
    wrapper_class=structlog.stdlib.BoundLogger,
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    cache_logger_on_first_use=True,
)

logger = structlog.get_logger()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    logger.info("Starting PolyProfil API", version=settings.app_version)
    yield
    # Cleanup
    logger.info("Shutting down PolyProfil API")
    await close_redis()
    await close_polymarket_client()


# Create FastAPI app
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Polymarket Profile Analyzer - Trading Analytics Platform",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# === PERFORMANCE MIDDLEWARE (order matters - first added = last executed) ===

# GZip compression middleware - compresses responses > 500 bytes
# Significantly reduces payload size for JSON responses
app.add_middleware(GZipMiddleware, minimum_size=500)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["X-Response-Time", "X-Cache-Status"],
)


# Request timing middleware for performance monitoring
@app.middleware("http")
async def add_timing_header(request: Request, call_next):
    """Add response timing header for performance monitoring."""
    start_time = time.perf_counter()
    response: Response = await call_next(request)
    process_time = (time.perf_counter() - start_time) * 1000  # Convert to ms
    response.headers["X-Response-Time"] = f"{process_time:.2f}ms"

    # Log slow requests (> 1 second)
    if process_time > 1000:
        logger.warning(
            "Slow request detected",
            path=request.url.path,
            method=request.method,
            duration_ms=process_time
        )

    return response


# Include routers
app.include_router(profiles_router, prefix="/api")
app.include_router(reports_router, prefix="/api")


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "name": settings.app_name,
        "version": settings.app_version,
        "docs": "/docs"
    }


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug
    )
