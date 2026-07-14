from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from enum import Enum


class DocumentStatus(str, Enum):
    PENDING_UPLOAD = "pending_upload"
    UPLOADED = "uploaded"
    APPROVED = "approved"
    REJECTED = "rejected"
    RE_UPLOAD = "re_upload_required"


class DocumentBase(BaseModel):
    client_id: int
    fy_id: int
    document_type: str = Field(..., min_length=2, max_length=100)
    file_title: str = Field(..., min_length=2, max_length=255)
    remarks: Optional[str] = None


class DocumentCreate(DocumentBase):
    pass


class DocumentUpdate(BaseModel):
    status: Optional[DocumentStatus] = None
    remarks: Optional[str] = None
    gdrive_file_id: Optional[str] = None
    gdrive_web_link: Optional[str] = None


class DocumentResponse(DocumentBase):
    id: int
    user_id: int
    file_name: str
    file_size: Optional[int] = None
    file_type: Optional[str] = None
    status: DocumentStatus
    gdrive_file_id: Optional[str] = None
    gdrive_web_link: Optional[str] = None
    local_path: Optional[str] = None
    uploaded_at: datetime
    updated_at: datetime
    uploaded_by: str
    fee_confirmed: bool
    fee_confirmed_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class DocumentUploadRequest(BaseModel):
    client_id: int
    fy_id: int
    document_type: str
    file_title: str
    remarks: Optional[str] = None


class DocumentStatusUpdate(BaseModel):
    status: DocumentStatus
    remarks: Optional[str] = None