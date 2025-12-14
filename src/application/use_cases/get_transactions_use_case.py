"""Use case for getting transactions."""
from uuid import UUID

from src.application.dto import TransactionListResponse, TransactionResponse
from src.application.services.transaction_service import TransactionService


class GetTransactionsUseCase:
    """Use case for getting transactions."""
    
    def __init__(self, transaction_service: TransactionService) -> None:
        """Initialize use case with service."""
        self.transaction_service = transaction_service
    
    async def execute(
        self,
        file_id: UUID,
        category: str | None = None,
        date_from: str | None = None,
        date_to: str | None = None,
        page: int = 1,
        page_size: int = 20,
    ) -> TransactionListResponse:
        """Execute getting transactions."""
        transactions = await self.transaction_service.get_transactions(
            file_id=file_id,
            category=category,
            date_from=date_from,
            date_to=date_to,
            page=page,
            page_size=page_size,
        )
        
        transaction_responses = [
            TransactionResponse(
                transaction_id=txn.transaction_id,
                date=txn.date,
                category=txn.category,
                amount=float(txn.amount),
                currency=txn.currency,
            )
            for txn in transactions
        ]
        
        return TransactionListResponse(
            transactions=transaction_responses,
            page=page,
            page_size=page_size,
            total=len(transaction_responses),  # Note: This is simplified, should query total count
        )

