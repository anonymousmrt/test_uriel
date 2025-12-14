"""Main FastAPI application."""
import logging
import sys
import time
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.exc import OperationalError

from src.infrastructure.database import Base, engine
from src.presentation.exceptions import AppException
from src.presentation.routes import auth, files

# Configure logging
logger = logging.getLogger(__name__)

# Constants
MAX_DB_RETRIES = 30
DB_RETRY_DELAY = 1
ALEMBIC_INI_PATH = Path("/app/alembic.ini")


def wait_for_database(max_retries: int = MAX_DB_RETRIES, retry_delay: int = DB_RETRY_DELAY) -> None:
    """Wait for database to be ready.
    
    Args:
        max_retries: Maximum number of retry attempts
        retry_delay: Delay between retries in seconds
        
    Raises:
        RuntimeError: If database is not available after max_retries
    """
    for attempt in range(1, max_retries + 1):
        try:
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            logger.info("Database connection established")
            return
        except OperationalError:
            if attempt >= max_retries:
                raise RuntimeError(
                    f"Could not connect to database after {max_retries} retries"
                )
            logger.debug(f"Database not ready, retrying ({attempt}/{max_retries})...")
            time.sleep(retry_delay)


def _get_alembic_config() -> tuple:
    """Get Alembic config without path conflicts.
    
    This function temporarily modifies sys.path to avoid conflict with
    local alembic/ directory when importing the alembic package.
    
    Returns:
        Tuple of (Config, command module, original_path for cleanup)
        
    Raises:
        FileNotFoundError: If alembic.ini is not found
        ImportError: If alembic package cannot be imported
    """
    if not ALEMBIC_INI_PATH.exists():
        raise FileNotFoundError(f"alembic.ini not found at {ALEMBIC_INI_PATH}")
    
    # Save original sys.path
    original_path = sys.path.copy()
    
    # Remove /app from sys.path to avoid importing local alembic/ directory
    # Keep only site-packages and system paths
    sys.path = [
        p for p in sys.path 
        if p and "/app" not in p and not p.endswith("/app")
    ]
    
    try:
        # Import alembic from site-packages
        from alembic.config import Config
        from alembic import command
        
        # Create config
        alembic_cfg = Config(str(ALEMBIC_INI_PATH))
        return alembic_cfg, command, original_path
    except ImportError as e:
        # Restore sys.path before raising
        sys.path = original_path
        raise ImportError(f"Could not import alembic: {e}") from e


def run_alembic_migrations() -> None:
    """Run Alembic migrations to create/update database schema.
    
    This function temporarily modifies sys.path to avoid conflict with
    local alembic/ directory when importing the alembic package.
    
    Raises:
        FileNotFoundError: If alembic.ini is not found
        RuntimeError: If migrations fail and fallback also fails
    """
    original_path = None
    try:
        alembic_cfg, command_module, original_path = _get_alembic_config()
        
        # Run migrations
        command_module.upgrade(alembic_cfg, "head")
        logger.info("Alembic migrations applied successfully")
    except (FileNotFoundError, ImportError) as e:
        logger.warning(f"Could not run Alembic migrations: {e}")
        _create_tables_fallback()
    except Exception as e:
        logger.warning(f"Could not run Alembic migrations: {e}")
        _create_tables_fallback()
    finally:
        # Restore original sys.path if it was modified
        if original_path is not None:
            sys.path = original_path


def _create_tables_fallback() -> None:
    """Fallback: create tables using Base.metadata.create_all().
    
    This is NOT RECOMMENDED for production. Use Alembic migrations instead.
    
    Raises:
        RuntimeError: If table creation fails
    """
    logger.warning(
        "⚠️  Falling back to Base.metadata.create_all() - "
        "NOT RECOMMENDED for production"
    )
    try:
        # Import models to register them with Base
        # These imports are needed to register models with SQLAlchemy Base
        from src.infrastructure.models import (  # noqa: F401
            FileModel,
            TransactionModel,
        )
        
        Base.metadata.create_all(bind=engine)
        logger.info("Tables created using Base.metadata.create_all()")
    except Exception as e:
        logger.error(f"Error in fallback: {e}")
        raise RuntimeError(f"Failed to create database tables: {e}") from e


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup/shutdown events.
    
    Handles:
    - Database connection readiness check
    - Alembic migrations execution
    """
    # Wait for database to be ready
    wait_for_database()
    
    # Run Alembic migrations
    try:
        run_alembic_migrations()
    except FileNotFoundError:
        logger.error("alembic.ini not found, cannot run migrations")
        raise
    
    yield
    # Cleanup if needed


app = FastAPI(
    title="CSV Data Transformer API",
    description="REST API for processing CSV transaction files",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:8000",
        "http://127.0.0.1:8000",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],  # Specific origins for credentials, or use ["*"] without credentials
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS", "PATCH"],
    allow_headers=["*"],
    expose_headers=["*"],
    max_age=600,
)


# Exception handlers
@app.exception_handler(AppException)
async def app_exception_handler(request, exc: AppException) -> JSONResponse:
    """Handle application exceptions.
    
    Args:
        request: FastAPI request object
        exc: Application exception
        
    Returns:
        JSONResponse with error details
    """
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail},
    )


# Include routers
app.include_router(auth.router)
app.include_router(files.router)


@app.get("/", tags=["root"])
async def root() -> dict[str, str]:
    """Root endpoint.
    
    Returns:
        API information
    """
    return {"message": "CSV Data Transformer API", "version": "1.0.0"}


@app.get("/health", tags=["health"])
async def health() -> dict[str, str]:
    """Health check endpoint.
    
    Returns:
        Health status
    """
    return {"status": "healthy"}

