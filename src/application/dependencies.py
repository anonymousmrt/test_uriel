"""Dependency injection container for creating application dependencies."""
from sqlalchemy.orm import Session

from src.application.services.file_service import FileService
from src.application.services.transaction_service import TransactionService
from src.application.use_cases.get_file_summary_use_case import GetFileSummaryUseCase
from src.application.use_cases.get_transactions_use_case import GetTransactionsUseCase
from src.application.use_cases.list_files_use_case import ListFilesUseCase
from src.application.use_cases.upload_file_use_case import UploadFileUseCase
from src.domain.repositories import FileRepository, FileStorage, TransactionRepository


class DependencyContainer:
    """Container for managing application dependencies.
    
    This class follows the Dependency Inversion Principle by providing
    factories that create use cases with their dependencies injected.
    All infrastructure-specific implementations are created here, keeping
    the presentation layer decoupled from infrastructure details.
    """
    
    def __init__(
        self,
        db: Session,
        file_repository: FileRepository | None = None,
        transaction_repository: TransactionRepository | None = None,
        file_storage: FileStorage | None = None,
    ) -> None:
        """Initialize dependency container.
        
        Args:
            db: Database session
            file_repository: Optional file repository (will be created if None)
            transaction_repository: Optional transaction repository (will be created if None)
            file_storage: Optional file storage (will be created if None)
        """
        self.db = db
        
        # Lazy import to avoid circular dependencies
        # These will be imported when needed
        self._file_repository = file_repository
        self._transaction_repository = transaction_repository
        self._file_storage = file_storage
    
    @property
    def file_repository(self) -> FileRepository:
        """Get file repository instance."""
        if self._file_repository is None:
            from src.infrastructure.repositories.file_repository import MySQLFileRepository
            
            self._file_repository = MySQLFileRepository(self.db)
        return self._file_repository
    
    @property
    def transaction_repository(self) -> TransactionRepository:
        """Get transaction repository instance."""
        if self._transaction_repository is None:
            from src.infrastructure.repositories.transaction_repository import MySQLTransactionRepository
            
            self._transaction_repository = MySQLTransactionRepository(self.db)
        return self._transaction_repository
    
    @property
    def file_storage(self) -> FileStorage:
        """Get file storage instance."""
        if self._file_storage is None:
            from src.infrastructure.config import settings
            from src.infrastructure.file_storage import LocalFileStorage
            
            self._file_storage = LocalFileStorage(upload_dir=settings.upload_dir)
        return self._file_storage
    
    def get_file_service(self) -> FileService:
        """Create and return FileService instance."""
        return FileService(
            file_repository=self.file_repository,
            file_storage=self.file_storage,
            transaction_repository=self.transaction_repository,
        )
    
    def get_transaction_service(self) -> TransactionService:
        """Create and return TransactionService instance."""
        return TransactionService(
            transaction_repository=self.transaction_repository,
        )
    
    def get_upload_file_use_case(self) -> UploadFileUseCase:
        """Create and return UploadFileUseCase instance."""
        return UploadFileUseCase(file_service=self.get_file_service())
    
    def get_list_files_use_case(self) -> ListFilesUseCase:
        """Create and return ListFilesUseCase instance."""
        file_service = FileService(
            file_repository=self.file_repository,
            file_storage=self.file_storage,
        )
        return ListFilesUseCase(file_service=file_service)
    
    def get_file_summary_use_case(self) -> GetFileSummaryUseCase:
        """Create and return GetFileSummaryUseCase instance."""
        return GetFileSummaryUseCase(transaction_service=self.get_transaction_service())
    
    def get_transactions_use_case(self) -> GetTransactionsUseCase:
        """Create and return GetTransactionsUseCase instance."""
        return GetTransactionsUseCase(transaction_service=self.get_transaction_service())

