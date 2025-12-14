"""File repository implementation."""
from uuid import UUID

from sqlalchemy.orm import Session

from src.domain.entities import FileMetadata
from src.domain.repositories import FileRepository
from src.infrastructure.models import FileModel


class MySQLFileRepository(FileRepository):
    """MySQL implementation of FileRepository."""
    
    def __init__(self, db: Session) -> None:
        """Initialize repository with database session."""
        self.db = db
    
    async def create(self, file_metadata: FileMetadata) -> FileMetadata:
        """Create and store file metadata."""
        db_file = FileModel(
            id=str(file_metadata.id),  # Convert UUID to string for MySQL
            filename=file_metadata.filename,
            size=file_metadata.size,
            upload_time=file_metadata.upload_time,
            file_path=file_metadata.file_path,
        )
        self.db.add(db_file)
        self.db.commit()
        self.db.refresh(db_file)
        return file_metadata
    
    async def get_by_id(self, file_id: UUID) -> FileMetadata | None:
        """Get file metadata by ID."""
        file_id_str = str(file_id)  # Convert UUID to string for MySQL
        db_file = self.db.query(FileModel).filter(FileModel.id == file_id_str).first()
        if not db_file:
            return None
        
        return FileMetadata(
            id=UUID(db_file.id),  # Convert string back to UUID
            filename=db_file.filename,
            size=db_file.size,
            upload_time=db_file.upload_time,
            file_path=db_file.file_path,
        )
    
    async def list_all(self) -> list[FileMetadata]:
        """List all file metadata."""
        db_files = self.db.query(FileModel).all()
        return [
            FileMetadata(
                id=UUID(db_file.id),  # Convert string back to UUID
                filename=db_file.filename,
                size=db_file.size,
                upload_time=db_file.upload_time,
                file_path=db_file.file_path,
            )
            for db_file in db_files
        ]

