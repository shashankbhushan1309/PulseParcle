"""
Database engine, session factory, and Base declarative class.
Uses SQLAlchemy with SQLite (easily swappable to PostgreSQL).
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from app.config import get_settings

settings = get_settings()

# For SQLite we need check_same_thread=False to allow FastAPI's async usage
connect_args = {}
if settings.DATABASE_URL.startswith("sqlite"):
    connect_args = {"check_same_thread": False}

engine = create_engine(
    settings.DATABASE_URL,
    connect_args=connect_args,
    echo=False,
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    """
    FastAPI dependency that yields a database session.
    Ensures the session is closed after request completes.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
