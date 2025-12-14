"""Transaction service for business logic."""
from uuid import UUID

from src.domain.repositories import TransactionRepository


class TransactionService:
    """Service for transaction operations."""
    
    def __init__(self, transaction_repository: TransactionRepository) -> None:
        """Initialize service with repository."""
        self.transaction_repository = transaction_repository
    
    async def get_summary(self, file_id: UUID) -> dict:
        """Get summary for transactions in a file."""
        return await self.transaction_repository.get_summary_by_file_id(file_id)
    
    async def get_transactions(
        self,
        file_id: UUID,
        category: str | None = None,
        date_from: str | None = None,
        date_to: str | None = None,
        page: int = 1,
        page_size: int = 20,
    ) -> list:
        """Get transactions with filters and pagination."""
        if page_size > 100:
            page_size = 100
        
        return await self.transaction_repository.get_by_file_id(
            file_id=file_id,
            category=category,
            date_from=date_from,
            date_to=date_to,
            page=page,
            page_size=page_size,
        )

