from sqlalchemy import Column, String, Integer, Float, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid

from app.db.base_class import Base

class Document(Base):
    __tablename__ = "documents"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    filename = Column(String(500), nullable=False)
    file_size = Column(Integer, nullable=True) 
    mime_type = Column(String(100), nullable=True)
    status = Column(String(50), default='uploaded', index=True, nullable=False)
    page_count = Column(Integer, default=0)
    processing_time = Column(Integer, nullable=True) 
    confidence_avg = Column(Float, nullable=True)
    needs_review = Column(Boolean, default=False, nullable=False)
    
    storage_path_raw = Column(String(500), nullable=True)
    storage_path_redacted = Column(String(500), nullable=True)
    
    task_id = Column(String(255), nullable=True) # Celery ID
    
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    uploaded_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    patient_id = Column(UUID(as_uuid=True), ForeignKey("patients.id"), nullable=True)
    
    processed_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    deleted = Column(Boolean, default=False, nullable=False)

    tenant = relationship("Tenant")
    uploader = relationship("User", foreign_keys=[uploaded_by])
    patient = relationship("Patient", back_populates="documents")
    detections = relationship("PHIDetection", back_populates="document", cascade="all, delete-orphan")
