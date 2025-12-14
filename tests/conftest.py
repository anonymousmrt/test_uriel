"""Pytest configuration and fixtures."""
import os
import tempfile

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from src.infrastructure.database import Base, get_db
from src.infrastructure.models import FileModel, TransactionModel  # Import models to register them
from src.main import app

# Test database configuration
# Use separate test database to avoid polluting production database
TEST_DB_NAME = os.getenv("TEST_DB_NAME", "csv_transformer_test")
TEST_DB_HOST = os.getenv("TEST_DB_HOST", os.getenv("DB_HOST", "mysql"))
TEST_DB_PORT = int(os.getenv("TEST_DB_PORT", os.getenv("DB_PORT", "3306")))
TEST_DB_USER = os.getenv("TEST_DB_USER", os.getenv("DB_USER", "csv_user"))
TEST_DB_PASSWORD = os.getenv("TEST_DB_PASSWORD", os.getenv("DB_PASSWORD", "csv_password"))

# Construct test database URL
TEST_DB_URL = f"mysql+pymysql://{TEST_DB_USER}:{TEST_DB_PASSWORD}@{TEST_DB_HOST}:{TEST_DB_PORT}/{TEST_DB_NAME}?charset=utf8mb4"

# Create test database engine
test_engine = create_engine(
    TEST_DB_URL,
    pool_pre_ping=True,
    pool_recycle=3600,
    echo=False,  # Set to True for SQL debugging
)
TestSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)


def create_test_database():
    """Create test database if it doesn't exist."""
    # Connect to MySQL server (without database)
    admin_url = f"mysql+pymysql://{TEST_DB_USER}:{TEST_DB_PASSWORD}@{TEST_DB_HOST}:{TEST_DB_PORT}/?charset=utf8mb4"
    admin_engine = create_engine(admin_url)
    
    with admin_engine.connect() as conn:
        # Create database if not exists
        conn.execute(text(f"CREATE DATABASE IF NOT EXISTS {TEST_DB_NAME}"))
        conn.commit()
    
    admin_engine.dispose()


def drop_test_database():
    """Drop test database."""
    admin_url = f"mysql+pymysql://{TEST_DB_USER}:{TEST_DB_PASSWORD}@{TEST_DB_HOST}:{TEST_DB_PORT}/?charset=utf8mb4"
    admin_engine = create_engine(admin_url)
    
    with admin_engine.connect() as conn:
        conn.execute(text(f"DROP DATABASE IF EXISTS {TEST_DB_NAME}"))
        conn.commit()
    
    admin_engine.dispose()


@pytest.fixture(scope="session", autouse=True)
def setup_test_database():
    """Setup test database once per test session."""
    create_test_database()
    
    # Create all tables
    Base.metadata.create_all(bind=test_engine)
    
    yield
    
    # Cleanup: Drop all tables (but keep database for next run)
    # Note: We don't drop tables to keep database structure for next test run
    # Base.metadata.drop_all(bind=test_engine)
    # Optionally drop database completely:
    # drop_test_database()


@pytest.fixture(scope="function", autouse=True)
def ensure_tables_exist():
    """Ensure tables exist before each test."""
    # Recreate tables if they don't exist (idempotent)
    Base.metadata.create_all(bind=test_engine)


@pytest.fixture(scope="function")
def db_session():
    """Create a test database session with transaction rollback."""
    # Create session
    session = TestSessionLocal()
    
    try:
        yield session
    finally:
        # Rollback all changes to clean up test data
        session.rollback()
        session.close()


@pytest.fixture(scope="function")
def client(db_session):
    """Create a test client with test database."""
    def override_get_db():
        try:
            yield db_session
        finally:
            pass
    
    app.dependency_overrides[get_db] = override_get_db
    
    # Note: FileStorage will use default upload_dir if not configured via env
    
    with TestClient(app) as test_client:
        yield test_client
    
    app.dependency_overrides.clear()


@pytest.fixture
def auth_token(client):
    """Get authentication token."""
    response = client.post(
        "/auth/token",
        json={"username": "admin", "password": "admin"},
    )
    return response.json()["access_token"]


@pytest.fixture
def sample_csv_content():
    """Sample CSV content for testing."""
    return """transaction_id,date,category,amount,currency
TXN001,2025-01-15,electronics,150.00,USD
TXN002,2025-01-15,groceries,45.50,USD
TXN003,2025-01-16,electronics,299.99,USD"""

