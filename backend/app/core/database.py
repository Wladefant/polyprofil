"""Database configuration with optimized connection pooling.

Performance Optimizations:
- Connection pooling with optimal pool_size and max_overflow
- Pool pre-ping to handle stale connections
- Pool recycle to prevent connection leaks
- Optimized session configuration
"""
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base
from sqlalchemy.pool import NullPool
from app.core.config import get_settings

settings = get_settings()

# Determine pool class based on environment
# Use NullPool for testing/debugging, QueuePool (default) for production
pool_class = None  # Use default QueuePool for connection pooling

engine = create_async_engine(
    settings.database_url,
    echo=settings.debug,
    # === CONNECTION POOL OPTIMIZATION ===
    pool_size=20,           # Increased base pool size for concurrent requests
    max_overflow=30,        # Additional connections when pool is exhausted
    pool_pre_ping=True,     # Check connection health before use
    pool_recycle=3600,      # Recycle connections every hour to prevent stale connections
    pool_timeout=30,        # Wait up to 30s for available connection
    # Performance tuning
    connect_args={
        "command_timeout": 60,     # Query timeout in seconds
        "server_settings": {
            "application_name": "polyprofil-api",
            "jit": "off",          # Disable JIT for faster query planning on simple queries
        }
    } if "postgresql" in settings.database_url else {},
)

AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,  # Prevent unnecessary refreshes after commit
    autocommit=False,
    autoflush=False,         # Disable autoflush for better control over DB operations
)

Base = declarative_base()


async def get_db() -> AsyncSession:
    """Dependency for getting database session.
    
    Uses async context manager for proper connection handling and cleanup.
    Optimized to avoid unnecessary commits on read-only operations.
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
            # Only commit if there are pending changes
            if session.new or session.dirty or session.deleted:
                await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def dispose_engine():
    """Dispose of all pooled connections.
    
    Call this during application shutdown for clean resource cleanup.
    """
    await engine.dispose()
