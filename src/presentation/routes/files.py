"""File routes."""
from uuid import UUID

from fastapi import APIRouter, Depends, File, UploadFile
from sqlalchemy.orm import Session

from src.application.dependencies import DependencyContainer
from src.application.dto import (
    FileListResponse,
    FileSummaryResponse,
    FileUploadResponse,
    TransactionListResponse,
)
from src.application.use_cases.get_file_summary_use_case import GetFileSummaryUseCase
from src.application.use_cases.get_transactions_use_case import GetTransactionsUseCase
from src.application.use_cases.list_files_use_case import ListFilesUseCase
from src.application.use_cases.upload_file_use_case import UploadFileUseCase
from src.infrastructure.database import get_db
from src.presentation.exceptions import FileNotFoundError
from src.presentation.middleware import get_current_user

router = APIRouter(prefix="/v1/files", tags=["files"])


def get_dependency_container(db: Session = Depends(get_db)) -> DependencyContainer:
    """Dependency to get dependency container."""
    return DependencyContainer(db=db)


def get_file_service(
    container: DependencyContainer = Depends(get_dependency_container),
) -> UploadFileUseCase:
    """Dependency to get upload file use case."""
    return container.get_upload_file_use_case()


def get_transaction_service(
    container: DependencyContainer = Depends(get_dependency_container),
) -> GetFileSummaryUseCase:
    """Dependency to get file summary use case."""
    return container.get_file_summary_use_case()


def get_transactions_use_case(
    container: DependencyContainer = Depends(get_dependency_container),
) -> GetTransactionsUseCase:
    """Dependency to get transactions use case."""
    return container.get_transactions_use_case()


def get_list_files_use_case(
    container: DependencyContainer = Depends(get_dependency_container),
) -> ListFilesUseCase:
    """Dependency to get list files use case."""
    return container.get_list_files_use_case()


@router.post("/upload", response_model=FileUploadResponse)
async def upload_file(
    file: UploadFile = File(...),
    _: dict = Depends(get_current_user),
    use_case: UploadFileUseCase = Depends(get_file_service),
) -> FileUploadResponse:
    """Upload a CSV file."""
    try:
        return await use_case.execute(file)
    except ValueError as e:
        from fastapi import HTTPException
        
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/{file_id}/summary", response_model=FileSummaryResponse)
async def get_file_summary(
    file_id: UUID,
    _: dict = Depends(get_current_user),
    use_case: GetFileSummaryUseCase = Depends(get_transaction_service),
    container: DependencyContainer = Depends(get_dependency_container),
) -> FileSummaryResponse:
    """Get file summary with aggregated data."""
    # Check if file exists
    file_metadata = await container.file_repository.get_by_id(file_id)
    if not file_metadata:
        raise FileNotFoundError(str(file_id))
    
    return await use_case.execute(file_id)


@router.get("/{file_id}/transactions", response_model=TransactionListResponse)
async def get_transactions(
    file_id: UUID,
    category: str | None = None,
    date_from: str | None = None,
    date_to: str | None = None,
    page: int = 1,
    page_size: int = 20,
    _: dict = Depends(get_current_user),
    use_case: GetTransactionsUseCase = Depends(get_transactions_use_case),
    container: DependencyContainer = Depends(get_dependency_container),
) -> TransactionListResponse:
    """Get transactions with filters and pagination."""
    # Check if file exists
    file_metadata = await container.file_repository.get_by_id(file_id)
    if not file_metadata:
        raise FileNotFoundError(str(file_id))
    
    return await use_case.execute(
        file_id=file_id,
        category=category,
        date_from=date_from,
        date_to=date_to,
        page=page,
        page_size=page_size,
    )


@router.get("", response_model=FileListResponse)
async def list_files(
    _: dict = Depends(get_current_user),
    use_case: ListFilesUseCase = Depends(get_list_files_use_case),
) -> FileListResponse:
    """List all uploaded files."""
    return await use_case.execute()

