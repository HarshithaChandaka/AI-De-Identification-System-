from typing import Optional, List, Dict, Any
from uuid import UUID
from datetime import datetime
from pydantic import BaseModel

# --- PHI Detection Schemas ---
class PHIDetectionBase(BaseModel):
    entity_type: str
    start_position: int
    end_position: int
    confidence: float
    original_text: str
    reviewed: bool = False
    corrected_text: Optional[str] = None

class PHIDetectionCreate(PHIDetectionBase):
    pass

class PHIDetectionUpdate(BaseModel):
    reviewed: bool = True
    corrected_text: Optional[str] = None

class PHIDetection(PHIDetectionBase):
    id: UUID
    document_id: UUID
    reviewed_at: Optional[datetime]
    reviewed_by: Optional[UUID]

    class Config:
        from_attributes = True

# --- Document Schemas ---
class DocumentBase(BaseModel):
    filename: str
    mime_type: Optional[str] = None
    file_size: Optional[int] = None

class DocumentCreate(DocumentBase):
    storage_path_raw: Optional[str] = None

class DocumentUpdate(BaseModel):
    status: Optional[str] = None
    needs_review: Optional[bool] = None

class DocumentInDBBase(DocumentBase):
    id: UUID
    status: str
    page_count: int
    confidence_avg: Optional[float] = None
    needs_review: bool
    storage_path_raw: Optional[str] = None
    storage_path_redacted: Optional[str] = None
    task_id: Optional[str] = None
    tenant_id: UUID
    created_at: datetime
    updated_at: datetime
    processed_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class Document(DocumentInDBBase):
    pass

class DocumentStatus(BaseModel):
    status: str
    progress: int
    message: Optional[str] = None
    confidence_avg: Optional[float] = None
    needs_review: Optional[bool] = None

class DetectionReview(BaseModel):
    detection_id: UUID
    accepted: bool
    correction: Optional[str] = None
