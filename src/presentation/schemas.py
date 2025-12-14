"""Pydantic schemas for API requests and responses."""
from pydantic import BaseModel


class TokenRequest(BaseModel):
    """Request schema for token generation."""
    
    username: str = "admin"  # Hardcoded for simplicity
    password: str = "admin"  # Hardcoded for simplicity


class TokenResponse(BaseModel):
    """Response schema for token."""
    
    access_token: str
    token_type: str = "bearer"


class ErrorResponse(BaseModel):
    """Error response schema."""
    
    detail: str

