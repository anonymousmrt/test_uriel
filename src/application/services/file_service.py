"""File service for business logic."""
import csv
from datetime import date, datetime
from decimal import Decimal
from io import StringIO
from uuid import UUID

from fastapi import UploadFile
from sqlalchemy.orm import Session

from src.domain.entities import FileMetadata, Transaction
from src.domain.repositories import FileRepository, FileStorage, TransactionRepository


class FileService:
    """Service for file operations."""
    
    def __init__(
        self,
        file_repository: FileRepository,
        file_storage: FileStorage,
        transaction_repository: TransactionRepository | None = None,
    ) -> None:
        """Initialize service with repositories."""
        self.file_repository = file_repository
        self.transaction_repository = transaction_repository
        self.file_storage = file_storage
    
    async def upload_file(self, file: UploadFile) -> FileMetadata:
        """Upload and process CSV file."""
        # Validate file type
        if not file.filename or not file.filename.endswith(".csv"):
            raise ValueError("File must be a CSV file")
        
        # Read file content first
        content = await file.read()
        file_content = content.decode("utf-8")
        
        # Save file (pass content to avoid reading file stream twice)
        file_id, file_path = await self.file_storage.save_file(file, content=content)
        
        # Parse CSV
        csv_reader = csv.DictReader(StringIO(file_content))
        
        # Validate CSV structure
        required_columns = {"transaction_id", "date", "category", "amount", "currency"}
        if not csv_reader.fieldnames or not required_columns.issubset(set(csv_reader.fieldnames)):
            raise ValueError(
                f"CSV must contain columns: {', '.join(sorted(required_columns))}"
            )
        
        # Parse transactions
        transactions: list[Transaction] = []
        for row in csv_reader:
            try:
                transaction = Transaction(
                    transaction_id=row["transaction_id"],
                    date=date.fromisoformat(row["date"]),
                    category=row["category"],
                    amount=Decimal(row["amount"]),
                    currency=row["currency"],
                    file_id=file_id,
                )
                transactions.append(transaction)
            except (ValueError, KeyError) as e:
                raise ValueError(f"Invalid transaction data: {e}")
        
        # Save file metadata
        file_metadata = FileMetadata(
            id=file_id,
            filename=file.filename or "unknown.csv",
            size=len(content),
            upload_time=datetime.now(),
            file_path=file_path,
        )
        
        await self.file_repository.create(file_metadata)
        
        # Save transactions
        if transactions and self.transaction_repository:
            await self.transaction_repository.create_many(transactions)
        
        return file_metadata
    
    async def get_file_by_id(self, file_id: UUID) -> FileMetadata | None:
        """Get file metadata by ID."""
        return await self.file_repository.get_by_id(file_id)
    
    async def list_files(self) -> list[FileMetadata]:
        """List all files."""
        return await self.file_repository.list_all()

