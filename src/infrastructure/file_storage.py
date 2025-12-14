"""File storage operations."""
import os
from pathlib import Path
from uuid import UUID, uuid4

from fastapi import UploadFile

from src.domain.repositories import FileStorage as FileStorageInterface


class LocalFileStorage(FileStorageInterface):
    """Local file system implementation of FileStorage."""
    
    def __init__(self, upload_dir: str = "./uploads") -> None:
        """Initialize file storage with upload directory."""
        self.upload_dir = Path(upload_dir)
        # Create directory with proper permissions
        self.upload_dir.mkdir(parents=True, exist_ok=True)
        # Set permissions: 755 for directory (rwxr-xr-x)
        os.chmod(self.upload_dir, 0o755)
    
    async def save_file(
        self, 
        file: UploadFile, 
        content: bytes | None = None
    ) -> tuple[UUID, str]:
        """Save uploaded file and return file ID and path.
        
        Args:
            file: UploadFile object (for filename)
            content: Optional pre-read content to avoid reading file stream twice
        
        Returns:
            Tuple of (file_id, file_path)
        """
        file_id = uuid4()
        file_extension = Path(file.filename or "").suffix or ".csv"
        file_path = self.upload_dir / f"{file_id}{file_extension}"
        
        # Use provided content or read from file
        if content is None:
            content = await file.read()
        
        # Ensure content is not None
        if content is None:
            raise ValueError("File content is empty")
        
        # Save file
        with open(file_path, "wb") as f:
            f.write(content)
        
        # Set file permissions: 644 (rw-r--r--)
        os.chmod(file_path, 0o644)
        
        return file_id, str(file_path)
    
    def get_file_path(self, file_id: UUID) -> Path | None:
        """Get file path by file ID."""
        # Search for file with this ID (could have different extensions)
        for file_path in self.upload_dir.glob(f"{file_id}.*"):
            if file_path.exists():
                return file_path
        return None
    
    def file_exists(self, file_id: UUID) -> bool:
        """Check if file exists."""
        return self.get_file_path(file_id) is not None

