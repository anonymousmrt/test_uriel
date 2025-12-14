"""Application configuration."""
import warnings
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings.
    
    All settings can be overridden via environment variables.
    Default values are for development only - use .env file for production.
    """
    
    # MySQL database settings
    db_host: str = "mysql"  # Can be overridden via DB_HOST env var
    db_port: int = 3306  # Can be overridden via DB_PORT env var
    db_user: str = "csv_user"  # Can be overridden via DB_USER env var
    db_password: str = "csv_password"  # Can be overridden via DB_PASSWORD env var
    db_name: str = "csv_transformer"  # Can be overridden via DB_NAME env var
    
    # Construct database URL
    @property
    def database_url(self) -> str:
        """Construct MySQL database URL."""
        return f"mysql+pymysql://{self.db_user}:{self.db_password}@{self.db_host}:{self.db_port}/{self.db_name}?charset=utf8mb4"
    
    # JWT settings
    secret_key: str = "your-secret-key-change-in-production"  # Can be overridden via SECRET_KEY env var
    algorithm: str = "HS256"  # Can be overridden via ALGORITHM env var
    token_expire_hours: int = 1  # Can be overridden via TOKEN_EXPIRE_HOURS env var
    
    # File upload settings
    upload_dir: str = "./uploads"  # Can be overridden via UPLOAD_DIR env var
    
    # Debug mode
    debug: bool = False  # Can be overridden via DEBUG env var
    
    # Authentication credentials (for simple auth)
    auth_username: str = "admin"  # Can be overridden via AUTH_USERNAME env var
    auth_password: str = "admin"  # Can be overridden via AUTH_PASSWORD env var
    
    class Config:
        env_file = ".env"
        case_sensitive = False
    
    def __init__(self, **kwargs):
        """Initialize settings and warn if using default sensitive values."""
        super().__init__(**kwargs)
        
        # Warn if using default secret key in production
        if self.secret_key == "your-secret-key-change-in-production" and not self.debug:
            warnings.warn(
                "Using default SECRET_KEY! Change it in production via .env file.",
                UserWarning,
                stacklevel=2
            )
        
        # Warn if using default auth credentials
        if self.auth_username == "admin" and self.auth_password == "admin" and not self.debug:
            warnings.warn(
                "Using default AUTH_USERNAME/AUTH_PASSWORD! Change them in production via .env file.",
                UserWarning,
                stacklevel=2
            )


settings = Settings()

