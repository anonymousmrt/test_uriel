"""Transaction repository implementation."""
from datetime import date as date_type
from decimal import Decimal
from uuid import UUID

from sqlalchemy import and_, func
from sqlalchemy.orm import Session

from src.domain.entities import Transaction
from src.domain.repositories import TransactionRepository
from src.infrastructure.models import TransactionModel


class MySQLTransactionRepository(TransactionRepository):
    """MySQL implementation of TransactionRepository."""
    
    def __init__(self, db: Session) -> None:
        """Initialize repository with database session."""
        self.db = db
    
    async def create_many(self, transactions: list[Transaction]) -> list[Transaction]:
        """Create multiple transactions."""
        db_transactions = [
            TransactionModel(
                transaction_id=txn.transaction_id,
                date=txn.date,
                category=txn.category,
                amount=txn.amount,
                currency=txn.currency,
                file_id=str(txn.file_id) if txn.file_id else None,  # Convert UUID to string
            )
            for txn in transactions
        ]
        self.db.add_all(db_transactions)
        self.db.commit()
        return transactions
    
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
        file_id_str = str(file_id)  # Convert UUID to string for MySQL
        query = self.db.query(TransactionModel).filter(TransactionModel.file_id == file_id_str)
        
        # Apply filters
        if category:
            query = query.filter(TransactionModel.category == category)
        
        if date_from:
            date_from_obj = date_type.fromisoformat(date_from)
            query = query.filter(TransactionModel.date >= date_from_obj)
        
        if date_to:
            date_to_obj = date_type.fromisoformat(date_to)
            query = query.filter(TransactionModel.date <= date_to_obj)
        
        # Apply pagination
        offset = (page - 1) * page_size
        db_transactions = query.offset(offset).limit(page_size).all()
        
        return [
            Transaction(
                transaction_id=txn.transaction_id,
                date=txn.date,
                category=txn.category,
                amount=Decimal(str(txn.amount)),
                currency=txn.currency,
                file_id=UUID(txn.file_id) if txn.file_id else None,  # Convert string back to UUID
            )
            for txn in db_transactions
        ]
    
    async def get_summary_by_file_id(self, file_id: UUID) -> dict:
        """Get aggregated summary for transactions in a file."""
        file_id_str = str(file_id)  # Convert UUID to string for MySQL
        query = self.db.query(TransactionModel).filter(TransactionModel.file_id == file_id_str)
        
        # Get all transactions for this file
        db_transactions = query.all()
        
        if not db_transactions:
            return {
                "total_transactions": 0,
                "total_amount": 0,
                "currency": None,
                "date_range": {"start": None, "end": None},
                "by_category": [],
            }
        
        # Calculate totals
        total_transactions = len(db_transactions)
        total_amount = sum(Decimal(str(txn.amount)) for txn in db_transactions)
        currency = db_transactions[0].currency if db_transactions else None
        
        # Date range
        dates = [txn.date for txn in db_transactions]
        date_start = min(dates) if dates else None
        date_end = max(dates) if dates else None
        
        # Group by category
        category_totals: dict[str, dict[str, int | Decimal]] = {}
        for txn in db_transactions:
            if txn.category not in category_totals:
                category_totals[txn.category] = {"count": 0, "total": Decimal("0")}
            category_totals[txn.category]["count"] += 1
            category_totals[txn.category]["total"] += Decimal(str(txn.amount))
        
        by_category = [
            {
                "category": cat,
                "count": data["count"],
                "total": float(data["total"]),
            }
            for cat, data in sorted(category_totals.items())
        ]
        
        return {
            "total_transactions": total_transactions,
            "total_amount": float(total_amount),
            "currency": currency,
            "date_range": {
                "start": date_start.isoformat() if date_start else None,
                "end": date_end.isoformat() if date_end else None,
            },
            "by_category": by_category,
        }

