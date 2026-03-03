"""
Shared test fixtures — sets up an in-memory SQLite database
and a FastAPI TestClient for all tests.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base, get_db
from app.main import app
from app.seed import seed_data


# ── In-memory SQLite for tests ──
TEST_DATABASE_URL = "sqlite:///./test_parcelpulse.db"
test_engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)


def override_get_db():
    """Override the production DB dependency with a test database."""
    db = TestSessionLocal()
    try:
        yield db
    finally:
        db.close()


# Override the DB dependency globally for all tests
app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(scope="session", autouse=True)
def setup_database():
    """Create all tables and seed data once for the entire test session."""
    Base.metadata.create_all(bind=test_engine)
    db = TestSessionLocal()
    seed_data(db)
    db.close()
    yield
    Base.metadata.drop_all(bind=test_engine)


@pytest.fixture()
def client():
    """Return a TestClient for the FastAPI app."""
    return TestClient(app)


@pytest.fixture()
def db_session():
    """Return a database session for direct DB queries in tests."""
    db = TestSessionLocal()
    try:
        yield db
    finally:
        db.close()
