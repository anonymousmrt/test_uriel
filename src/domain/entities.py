"""Domain entities representing core business objects."""
from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal
from uuid import UUID


@dataclass
class Transaction:
    """Transaction entity representing a single transaction record."""
    
    transaction_id: str
    date: date
    category: str
    amount: Decimal
    currency: str
    file_id: UUID | None = None
    
    def __post_init__(self) -> None:
        """Validate transaction data."""
        if self.amount < 0:
            raise ValueError("Amount cannot be negative")


@dataclass
class FileMetadata:
    """File metadata entity representing uploaded file information."""
    
    id: UUID
    filename: str
    size: int
    upload_time: datetime
    file_path: str
    
    def __post_init__(self) -> None:
        """Validate file metadata."""
        if self.size < 0:
            raise ValueError("File size cannot be negative")

