"""Use case for listing files."""
from src.application.dto import FileListResponse, FileUploadResponse
from src.application.services.file_service import FileService


class ListFilesUseCase:
    """Use case for listing all files."""
    
    def __init__(self, file_service: FileService) -> None:
        """Initialize use case with service."""
        self.file_service = file_service
    
    async def execute(self) -> FileListResponse:
        """Execute listing files."""
        files = await self.file_service.list_files()
        
        file_responses = [
            FileUploadResponse(
                id=file.id,
                filename=file.filename,
                size=file.size,
                upload_time=file.upload_time,
            )
            for file in files
        ]
        
        return FileListResponse(files=file_responses)

