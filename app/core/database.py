"""Database configuration and session management."""

from typing import AsyncGenerator, Generator
from sqlalchemy import create_engine
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import Session, declarative_base, sessionmaker

from app.core.config import settings

# Convert postgres:// to postgresql:// if needed
database_url = str(settings.database_url)
if database_url.startswith("postgresql://"):
    database_url = database_url.replace("postgresql://", "postgresql+psycopg2://", 1)

# SQLAlchemy engines
engine = create_engine(
    database_url,
    pool_pre_ping=True,
    pool_size=10,
    max_overflow=20,
)

# Note: Async engine requires asyncpg driver
# Uncomment and install asyncpg if needed:
# async_engine = create_async_engine(
#     async_database_url,
#     pool_pre_ping=True,
#     pool_size=10,
#     max_overflow=20,
#     echo=settings.debug,
# )

# Session factories
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)

# AsyncSessionLocal = async_sessionmaker(
#     async_engine,
#     class_=AsyncSession,
#     expire_on_commit=False,
# )

# Declarative base
Base = declarative_base()


# Dependency for FastAPI
def get_db() -> Generator[Session, None, None]:
    """Get database session for synchronous operations."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# async def get_async_db() -> AsyncGenerator[AsyncSession, None]:
#     """Get database session for asynchronous operations."""
#     async with AsyncSessionLocal() as session:
#         try:
#             yield session
#         finally:
#             await session.close()


# Initialize database tables
def init_db() -> None:
    """Initialize database tables."""
    Base.metadata.create_all(bind=engine)

