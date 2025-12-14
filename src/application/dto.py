"""Data Transfer Objects for application layer."""
from datetime import date, datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, Field


class FileUploadResponse(BaseModel):
    """Response DTO for file upload."""
    
    id: UUID
    filename: str
    size: int
    upload_time: datetime


class FileSummaryResponse(BaseModel):
    """Response DTO for file summary."""
    
    file_id: UUID
    total_transactions: int
    total_amount: float
    currency: str | None
    date_range: dict[str, str | None]
    by_category: list[dict[str, str | int | float]]


class TransactionResponse(BaseModel):
    """Response DTO for transaction."""
    
    transaction_id: str
    date: date
    category: str
    amount: float
    currency: str


class TransactionListResponse(BaseModel):
    """Response DTO for paginated transaction list."""
    
    transactions: list[TransactionResponse]
    page: int
    page_size: int
    total: int


class FileListResponse(BaseModel):
    """Response DTO for file list."""
    
    files: list[FileUploadResponse]

