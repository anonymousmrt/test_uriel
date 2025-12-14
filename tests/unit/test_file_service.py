"""Unit tests for FileService."""
from datetime import datetime
from unittest.mock import AsyncMock, MagicMock, Mock
from uuid import uuid4

import pytest

from src.application.services.file_service import FileService
from src.domain.entities import FileMetadata, Transaction
from src.domain.repositories import FileStorage


@pytest.fixture
def mock_file_repository():
    """Mock file repository."""
    return Mock()


@pytest.fixture
def mock_transaction_repository():
    """Mock transaction repository."""
    return Mock()


@pytest.fixture
def mock_file_storage():
    """Mock file storage."""
    storage = Mock(spec=FileStorage)
    storage.save_file = AsyncMock(return_value=("test-file-id", "./uploads/test-file-id.csv"))
    return storage


@pytest.fixture
def file_service(mock_file_repository, mock_transaction_repository, mock_file_storage):
    """Create FileService instance."""
    return FileService(mock_file_repository, mock_file_storage, mock_transaction_repository)


@pytest.fixture
def sample_csv_file():
    """Create a mock CSV file."""
    content = """transaction_id,date,category,amount,currency
TXN001,2025-01-15,electronics,150.00,USD
TXN002,2025-01-15,groceries,45.50,USD"""
    
    file = MagicMock()
    file.filename = "test.csv"
    file.read = AsyncMock(return_value=content.encode("utf-8"))
    return file


@pytest.mark.asyncio
async def test_upload_file_success(file_service, sample_csv_file, mock_file_repository, mock_transaction_repository):
    """Test successful file upload."""
    mock_file_repository.create = AsyncMock()
    mock_transaction_repository.create_many = AsyncMock()
    
    result = await file_service.upload_file(sample_csv_file)
    
    assert isinstance(result, FileMetadata)
    assert result.filename == "test.csv"
    mock_file_repository.create.assert_called_once()
    mock_transaction_repository.create_many.assert_called_once()


@pytest.mark.asyncio
async def test_upload_file_invalid_format(file_service):
    """Test file upload with invalid format."""
    file = MagicMock()
    file.filename = "test.txt"
    
    with pytest.raises(ValueError, match="File must be a CSV file"):
        await file_service.upload_file(file)


@pytest.mark.asyncio
async def test_upload_file_invalid_csv_structure(file_service):
    """Test file upload with invalid CSV structure."""
    file = MagicMock()
    file.filename = "test.csv"
    file.read = AsyncMock(return_value=b"invalid,columns\n1,2")
    
    with pytest.raises(ValueError):
        await file_service.upload_file(file)


@pytest.mark.asyncio
async def test_get_file_by_id(file_service, mock_file_repository):
    """Test getting file by ID."""
    from uuid import uuid4
    
    file_id = uuid4()
    expected_file = FileMetadata(
        id=file_id,
        filename="test.csv",
        size=100,
        upload_time=datetime.now(),
        file_path="./uploads/test.csv",
    )
    
    mock_file_repository.get_by_id = AsyncMock(return_value=expected_file)
    
    result = await file_service.get_file_by_id(file_id)
    
    assert result == expected_file
    mock_file_repository.get_by_id.assert_called_once_with(file_id)


@pytest.mark.asyncio
async def test_list_files(file_service, mock_file_repository):
    """Test listing all files."""
    from uuid import uuid4
    
    files = [
        FileMetadata(
            id=uuid4(),
            filename="test1.csv",
            size=100,
            upload_time=datetime.now(),
            file_path="./uploads/test1.csv",
        ),
        FileMetadata(
            id=uuid4(),
            filename="test2.csv",
            size=200,
            upload_time=datetime.now(),
            file_path="./uploads/test2.csv",
        ),
    ]
    
    mock_file_repository.list_all = AsyncMock(return_value=files)
    
    result = await file_service.list_files()
    
    assert len(result) == 2
    assert result == files
    mock_file_repository.list_all.assert_called_once()

