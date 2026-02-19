from typing import Optional, Dict, Any
from uuid import UUID
from datetime import datetime
from pydantic import BaseModel

class AuditLogBase(BaseModel):
    action: str
    phi_summary: Optional[Dict[str, Any]] = None
    confidence_scores: Optional[Dict[str, Any]] = None
    document_hash: Optional[str] = None
    redacted_hash: Optional[str] = None
    system_version: Optional[str] = None
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None

class AuditLogCreate(AuditLogBase):
    user_id: Optional[UUID] = None
    document_id: Optional[UUID] = None
    tenant_id: UUID

class AuditLog(AuditLogBase):
    id: UUID
    user_id: Optional[UUID] = None
    document_id: Optional[UUID] = None
    tenant_id: UUID
    created_at: datetime
    
    # Optional nested models for UI convenience if needed, 
    # but sticking to IDs for now or using separate fetches.
    # user_email: Optional[str] = None 

    class Config:
        from_attributes = True
