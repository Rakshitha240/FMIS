"""Shared fixtures for the FastAPI backend test suite.

Tests run against an isolated in-memory SQLite database. The application's
``get_db`` dependency is overridden so the development ``fmis.db`` file is
never read or written.
"""

import os

# Configure the app before importing it. These values keep the test runs
# hermetic: in-memory database, no demo seeding, and non-Secure cookies so the
# TestClient can round-trip them over plain HTTP.
os.environ["DATABASE_URL"] = "sqlite://"
os.environ["SECRET_KEY"] = "test-secret-key-not-for-production"
os.environ["COOKIE_SECURE"] = "false"
os.environ["SEED_ON_START"] = "false"

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app


@pytest.fixture()
def db_engine():
    """Create a fresh in-memory database for a single test."""
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    try:
        yield engine
    finally:
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


@pytest.fixture()
def client_factory(db_engine):
    """Return a factory that builds isolated clients sharing the test database.

    Each client keeps its own cookie jar, which lets a test act as multiple
    users at the same time.
    """
    testing_session = sessionmaker(
        bind=db_engine,
        autoflush=False,
        autocommit=False,
        expire_on_commit=False,
    )

    def override_get_db():
        db = testing_session()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    clients: list[TestClient] = []

    def factory() -> TestClient:
        test_client = TestClient(app, base_url="http://testserver")
        clients.append(test_client)
        return test_client

    try:
        yield factory
    finally:
        for test_client in clients:
            test_client.close()
        app.dependency_overrides.pop(get_db, None)


@pytest.fixture()
def client(client_factory):
    """A single anonymous API client."""
    return client_factory()
