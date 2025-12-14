"""Authentication routes."""
from fastapi import APIRouter, HTTPException

from src.infrastructure.auth import create_access_token
from src.infrastructure.config import settings
from src.presentation.schemas import TokenRequest, TokenResponse

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/token", response_model=TokenResponse)
async def get_token(request: TokenRequest) -> TokenResponse:
    """Generate JWT token.
    
    Credentials are configured via AUTH_USERNAME and AUTH_PASSWORD environment variables.
    Default values are for development only.
    """
    # Authentication check using settings from environment variables
    if (
        request.username != settings.auth_username
        or request.password != settings.auth_password
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid username or password",
        )
    
    # Create token
    access_token = create_access_token(data={"sub": request.username})
    
    return TokenResponse(access_token=access_token, token_type="bearer")

