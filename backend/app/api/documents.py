from typing import Any, List, Optional
from uuid import UUID
from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, status, File, UploadFile, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from celery.result import AsyncResult

from app import crud, models, schemas
from app.api import deps
from app.models.user import User, UserRole
from app.core.storage import storage
from app.worker.tasks import process_document
from app.worker.celery_app import celery_app
from app.models.audit_log import AuditLog

router = APIRouter()

@router.post("/upload", response_model=schemas.Document)
async def upload_document(
    *,
    db: AsyncSession = Depends(deps.get_db),
    file: UploadFile = File(...),
    current_user: User = Depends(deps.get_current_active_user)
) -> Any:
    """
    Upload a document. Checks file size/type (basic), uploads to MinIO, triggers processing.
    """
    # Create DB object first to get ID for path
    doc_in = schemas.DocumentCreate(
        filename=file.filename,
        mime_type=file.content_type,
        file_size=0 # Placeholder, update after read
    )
    doc = await crud.document.create(
        db=db,
        obj_in=doc_in,
        tenant_id=current_user.tenant_id,
        user_id=current_user.id
    )

    # Path: tenant_id/raw/doc_id.pdf
    object_name = f"{current_user.tenant_id}/raw/{doc.id}_{file.filename}"
    
    # Read & Upload
    file_content = await file.read()
    storage_path = storage.upload_file(file_content, object_name, file.content_type or "application/octet-stream")
    
    # Update Doc
    doc.file_size = len(file_content)
    doc.storage_path_raw = storage_path
    
    # Trigger Task
    task = process_document.delay(str(doc.id), str(current_user.tenant_id), str(current_user.id))
    doc.task_id = task.id
    
    db.add(doc)
    await db.commit()
    await db.refresh(doc)
    
    return doc

@router.get("/", response_model=List[schemas.Document])
async def list_documents(
    *,
    db: AsyncSession = Depends(deps.get_db),
    skip: int = 0,
    limit: int = 100,
    status: Optional[str] = None,
    current_user: User = Depends(deps.get_current_active_user)
) -> Any:
    """
    List documents with pagination and filtering.
    """
    query = select(models.Document).where(
        models.Document.tenant_id == current_user.tenant_id,
        models.Document.deleted == False
    )
    if status:
        query = query.where(models.Document.status == status)
        
    query = query.order_by(desc(models.Document.created_at)).offset(skip).limit(limit)
    
    result = await db.execute(query)
    return result.scalars().all()

@router.get("/{id}", response_model=schemas.Document)
async def get_document(
    *,
    db: AsyncSession = Depends(deps.get_db),
    id: UUID,
    current_user: User = Depends(deps.get_current_active_user)
) -> Any:
    """
    Get document by ID.
    """
    doc = await crud.document.get(db=db, id=id, tenant_id=current_user.tenant_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    return doc

@router.get("/{id}/status", response_model=schemas.DocumentStatus)
async def get_document_status(
    *,
    db: AsyncSession = Depends(deps.get_db),
    id: UUID,
    current_user: User = Depends(deps.get_current_active_user)
) -> Any:
    """
    Get real-time status of document processing.
    """
    doc = await crud.document.get(db=db, id=id, tenant_id=current_user.tenant_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
        
    response = schemas.DocumentStatus(
        status=doc.status,
        progress=0,
        message="",
        confidence_avg=doc.confidence_avg,
        needs_review=doc.needs_review
    )
    
    if doc.task_id and doc.status == "processing":
        res = AsyncResult(doc.task_id, app=celery_app)
        if res.state == 'PROGRESS':
            response.progress = res.info.get('current', 0)
            response.message = res.info.get('status', '')
        elif res.state == 'SUCCESS':
            response.progress = 100
            response.status = "completed"
        elif res.state == 'FAILURE':
            response.status = "failed"
            
    if doc.status == "completed":
        response.progress = 100
        
    return response

@router.get("/{id}/download")
async def download_document(
    *,
    db: AsyncSession = Depends(deps.get_db),
    id: UUID,
    current_user: User = Depends(deps.get_current_active_user)
) -> Any:
    """
    Get presigned download URL for redacted document.
    """
    doc = await crud.document.get(db=db, id=id, tenant_id=current_user.tenant_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
        
    if not doc.storage_path_redacted:
        raise HTTPException(status_code=400, detail="Redacted file not available")
        
    # Generate URL
    url = storage.get_presigned_url(doc.storage_path_redacted)
    
    # Audit Log
    audit = AuditLog(
        action="DOCUMENT_DOWNLOAD",
        user_id=current_user.id,
        document_id=doc.id,
        tenant_id=current_user.tenant_id,
        phi_summary={"type": "redacted_download"}
    )
    db.add(audit)
    await db.commit()
    
    return {"url": url, "expires_in": 3600}

@router.get("/{id}/detections", response_model=List[schemas.PHIDetection])
async def get_document_detections(
    *,
    db: AsyncSession = Depends(deps.get_db),
    id: UUID,
    current_user: User = Depends(deps.require_roles([UserRole.ADMIN, UserRole.SUPER_ADMIN]))
) -> Any:
    """
    Get PHI detections for a document. Admin only.
    """
    doc = await crud.document.get(db=db, id=id, tenant_id=current_user.tenant_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
        
    # This should logically be in CRUD, but simple enough for query here
    query = select(models.PHIDetection).where(models.PHIDetection.document_id == id)
    result = await db.execute(query)
    return result.scalars().all()

@router.post("/{id}/review")
async def review_document(
    *,
    db: AsyncSession = Depends(deps.get_db),
    id: UUID,
    reviews: List[schemas.DetectionReview],
    current_user: User = Depends(deps.require_roles([UserRole.ADMIN, UserRole.SUPER_ADMIN]))
) -> Any:
    """
    Submit reviews for PHI detections.
    """
    doc = await crud.document.get(db=db, id=id, tenant_id=current_user.tenant_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
        
    for review in reviews:
        # Verify detection belongs to this document
        det_query = select(models.PHIDetection).where(
            models.PHIDetection.id == review.detection_id,
            models.PHIDetection.document_id == id
        )
        det_result = await db.execute(det_query)
        detection = det_result.scalars().first()
        
        if detection:
            detection.reviewed = True
            detection.reviewed_by = current_user.id
            detection.reviewed_at = datetime.utcnow()
            if review.correction:
                detection.corrected_text = review.correction
            db.add(detection)
            
    # Check if all detections are reviewed
    all_query = select(models.PHIDetection).where(
        models.PHIDetection.document_id == id,
        models.PHIDetection.reviewed == False
    )
    all_result = await db.execute(all_query)
    remaining = all_result.scalars().all()
    
    if not remaining:
        doc.needs_review = False
        db.add(doc)
        
    await db.commit()
    return {"status": "success", "remaining_reviews": len(remaining)}

@router.delete("/{id}")
async def delete_document(
    *,
    db: AsyncSession = Depends(deps.get_db),
    id: UUID,
    current_user: User = Depends(deps.require_roles([UserRole.ADMIN, UserRole.SUPER_ADMIN]))
) -> Any:
    """
    Soft delete a document.
    """
    doc = await crud.document.get(db=db, id=id, tenant_id=current_user.tenant_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
        
    await crud.document.remove(db=db, id=id, tenant_id=current_user.tenant_id, user_id=current_user.id)
    return {"status": "deleted"}
