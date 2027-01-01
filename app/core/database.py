"""PostgreSQL database connection and session helper."""

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

from app.core.config import settings

# Create the SQLAlchemy engine using DATABASE_URL from .env
# pool_pre_ping=True checks that a connection is alive before using it
engine = create_engine(settings.DATABASE_URL, pool_pre_ping=True)

# Session factory: each request gets its own database session
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class that all SQLAlchemy models (User, Query) will inherit from
Base = declarative_base()


def get_db():
    """FastAPI dependency that provides a DB session and closes it after the request."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
