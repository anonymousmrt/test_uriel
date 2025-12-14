"""Authentication middleware."""
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from src.infrastructure.auth import decode_access_token
from src.presentation.exceptions import AuthenticationError

security = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
) -> dict:
    """Dependency to get current authenticated user from JWT token."""
    try:
        token = credentials.credentials
        payload = decode_access_token(token)
        return payload
    except ValueError:
        raise AuthenticationError("Invalid or expired token")

