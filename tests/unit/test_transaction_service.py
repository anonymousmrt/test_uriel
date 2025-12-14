"""Unit tests for TransactionService."""
from decimal import Decimal
from unittest.mock import AsyncMock, Mock

import pytest

from src.application.services.transaction_service import TransactionService
from src.domain.entities import Transaction


@pytest.fixture
def mock_transaction_repository():
    """Mock transaction repository."""
    return Mock()


@pytest.fixture
def transaction_service(mock_transaction_repository):
    """Create TransactionService instance."""
    return TransactionService(mock_transaction_repository)


@pytest.mark.asyncio
async def test_get_summary(transaction_service, mock_transaction_repository):
    """Test getting transaction summary."""
    from uuid import uuid4
    
    file_id = uuid4()
    expected_summary = {
        "total_transactions": 3,
        "total_amount": 495.49,
        "currency": "USD",
        "date_range": {"start": "2025-01-15", "end": "2025-01-16"},
        "by_category": [
            {"category": "electronics", "count": 2, "total": 449.99},
            {"category": "groceries", "count": 1, "total": 45.5},
        ],
    }
    
    mock_transaction_repository.get_summary_by_file_id = AsyncMock(return_value=expected_summary)
    
    result = await transaction_service.get_summary(file_id)
    
    assert result == expected_summary
    mock_transaction_repository.get_summary_by_file_id.assert_called_once_with(file_id)


@pytest.mark.asyncio
async def test_get_transactions(transaction_service, mock_transaction_repository):
    """Test getting transactions with filters."""
    from datetime import date
    from uuid import uuid4
    
    file_id = uuid4()
    expected_transactions = [
        Transaction(
            transaction_id="TXN001",
            date=date(2025, 1, 15),
            category="electronics",
            amount=Decimal("150.00"),
            currency="USD",
            file_id=file_id,
        ),
    ]
    
    mock_transaction_repository.get_by_file_id = AsyncMock(return_value=expected_transactions)
    
    result = await transaction_service.get_transactions(
        file_id=file_id,
        category="electronics",
        page=1,
        page_size=20,
    )
    
    assert len(result) == 1
    assert result[0].transaction_id == "TXN001"
    mock_transaction_repository.get_by_file_id.assert_called_once()


@pytest.mark.asyncio
async def test_get_transactions_page_size_limit(transaction_service, mock_transaction_repository):
    """Test that page_size is limited to 100."""
    from uuid import uuid4
    
    file_id = uuid4()
    mock_transaction_repository.get_by_file_id = AsyncMock(return_value=[])
    
    await transaction_service.get_transactions(file_id=file_id, page_size=150)
    
    # Should be limited to 100
    call_args = mock_transaction_repository.get_by_file_id.call_args
    assert call_args.kwargs["page_size"] == 100

