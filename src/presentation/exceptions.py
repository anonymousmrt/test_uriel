"""Custom exceptions for the application."""
from fastapi import HTTPException, status


class AppException(HTTPException):
    """Base application exception."""
    
    def __init__(self, detail: str, status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR) -> None:
        """Initialize exception."""
        super().__init__(status_code=status_code, detail=detail)


class FileNotFoundError(AppException):
    """File not found exception."""
    
    def __init__(self, file_id: str) -> None:
        """Initialize exception."""
        super().__init__(
            detail=f"File with ID {file_id} not found",
            status_code=status.HTTP_404_NOT_FOUND,
        )


class InvalidFileFormatError(AppException):
    """Invalid file format exception."""
    
    def __init__(self, detail: str = "Invalid file format") -> None:
        """Initialize exception."""
        super().__init__(
            detail=detail,
            status_code=status.HTTP_400_BAD_REQUEST,
        )


class AuthenticationError(AppException):
    """Authentication error exception."""
    
    def __init__(self, detail: str = "Invalid authentication credentials") -> None:
        """Initialize exception."""
        super().__init__(
            detail=detail,
            status_code=status.HTTP_401_UNAUTHORIZED,
        )

