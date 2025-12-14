"""Use case for getting file summary."""
from uuid import UUID

from src.application.dto import FileSummaryResponse
from src.application.services.transaction_service import TransactionService


class GetFileSummaryUseCase:
    """Use case for getting file summary."""
    
    def __init__(self, transaction_service: TransactionService) -> None:
        """Initialize use case with service."""
        self.transaction_service = transaction_service
    
    async def execute(self, file_id: UUID) -> FileSummaryResponse:
        """Execute getting file summary."""
        summary = await self.transaction_service.get_summary(file_id)
        
        return FileSummaryResponse(
            file_id=file_id,
            total_transactions=summary["total_transactions"],
            total_amount=summary["total_amount"],
            currency=summary["currency"],
            date_range=summary["date_range"],
            by_category=summary["by_category"],
        )

