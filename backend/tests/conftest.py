"""Test configuration and fixtures."""
import pytest


# Configure test environment BEFORE any app imports
import os
os.environ["SECRET_KEY"] = "test-secret-key-for-testing-only"

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool


SQLALCHEMY_DATABASE_URL = "sqlite://"
test_engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)


# Patch the database module before app imports
import app.db.database as database_module
original_get_db = database_module.get_db


def test_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


# Replace the engine and session factory
database_module.engine = test_engine
database_module.SessionLocal = TestingSessionLocal


# Now import app and set up tables
from app.db.base import Base
from fastapi.testclient import TestClient

# Create tables
Base.metadata.create_all(bind=test_engine)


@pytest.fixture(scope="session")
def engine():
    return test_engine


@pytest.fixture
def db_session():
    """Provide a clean session for each test with transaction rollback."""
    connection = test_engine.connect()
    transaction = connection.begin()
    session = TestingSessionLocal(bind=connection)

    yield session

    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture
def client():
    from app.main import app

    # Override the get_db dependency
    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[original_get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


@pytest.fixture
def test_user(client):
    response = client.post(
        "/api/auth/register",
        json={
            "email": "test@example.com",
            "username": "testuser",
            "password": "Testpass1",
        },
    )
    assert response.status_code == 201
    return response.json()


@pytest.fixture
def auth_headers(test_user):
    token = test_user["access_token"]
    return {"Authorization": f"Bearer {token}"}
