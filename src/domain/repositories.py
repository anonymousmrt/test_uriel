"""Abstract repository interfaces following Repository Pattern."""
from abc import ABC, abstractmethod
from uuid import UUID

from fastapi import UploadFile

from src.domain.entities import FileMetadata, Transaction


class FileRepository(ABC):
    """Abstract repository for file metadata operations."""
    
    @abstractmethod
    async def create(self, file_metadata: FileMetadata) -> FileMetadata:
        """Create and store file metadata."""
        pass
    
    @abstractmethod
    async def get_by_id(self, file_id: UUID) -> FileMetadata | None:
        """Get file metadata by ID."""
        pass
    
    @abstractmethod
    async def list_all(self) -> list[FileMetadata]:
        """List all file metadata."""
        pass


class TransactionRepository(ABC):
    """Abstract repository for transaction operations."""
    
    @abstractmethod
    async def create_many(self, transactions: list[Transaction]) -> list[Transaction]:
        """Create multiple transactions."""
        pass
    
    @abstractmethod
    async def get_by_file_id(
        self,
        file_id: UUID,
        category: str | None = None,
        date_from: str | None = None,
        date_to: str | None = None,
        page: int = 1,
        page_size: int = 20,
    ) -> list[Transaction]:
        """Get transactions by file ID with optional filters and pagination."""
        pass
    
    @abstractmethod
    async def get_summary_by_file_id(self, file_id: UUID) -> dict:
        """Get aggregated summary for transactions in a file."""
        pass


class FileStorage(ABC):
    """Abstract interface for file storage operations."""
    
    @abstractmethod
    async def save_file(
        self,
        file: UploadFile,
        content: bytes | None = None,
    ) -> tuple[UUID, str]:
        """Save uploaded file and return file ID and path.
        
        Args:
            file: UploadFile object (for filename)
            content: Optional pre-read content to avoid reading file stream twice
        
        Returns:
            Tuple of (file_id, file_path)
        """
        pass
    
    @abstractmethod
    def file_exists(self, file_id: UUID) -> bool:
        """Check if file exists."""
        pass

