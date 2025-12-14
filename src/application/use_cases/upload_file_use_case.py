"""Use case for uploading files."""
from fastapi import UploadFile

from src.application.dto import FileUploadResponse
from src.application.services.file_service import FileService


class UploadFileUseCase:
    """Use case for uploading a CSV file."""
    
    def __init__(self, file_service: FileService) -> None:
        """Initialize use case with service."""
        self.file_service = file_service
    
    async def execute(self, file: UploadFile) -> FileUploadResponse:
        """Execute file upload."""
        file_metadata = await self.file_service.upload_file(file)
        
        return FileUploadResponse(
            id=file_metadata.id,
            filename=file_metadata.filename,
            size=file_metadata.size,
            upload_time=file_metadata.upload_time,
        )

