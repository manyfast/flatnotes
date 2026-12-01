from abc import ABC, abstractmethod

from fastapi import UploadFile
from fastapi.responses import FileResponse

from .models import AttachmentCreateResponse


class AttachmentTooLargeError(Exception):
    """Raised when an uploaded attachment exceeds the configured size
    limit."""

    def __init__(self, max_size_mb: int):
        self.max_size_mb = max_size_mb
        super().__init__(
            f"Attachment exceeds the maximum size of {max_size_mb} MB."
        )


class BaseAttachments(ABC):
    @abstractmethod
    def create(self, file: UploadFile) -> AttachmentCreateResponse:
        """Create a new attachment."""
        pass

    @abstractmethod
    def get(self, filename: str) -> FileResponse:
        """Get a specific attachment."""
        pass
