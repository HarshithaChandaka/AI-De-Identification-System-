from typing import Any, List, Dict
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, text, desc
from fastapi import APIRouter, Depends

from app import crud, models, schemas
from app.api import deps
from app.models.user import User

router = APIRouter()

@router.get("/stats", response_model=schemas.DashboardStats)
async def get_dashboard_stats(
    *,
    db: AsyncSession = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_active_user)
) -> Any:
    """
    Get aggregated dashboard statistics.
    """
    tenant_id = current_user.tenant_id
    
    # 1. Base Counts
    # Total Docs
    total_docs_query = select(func.count(models.Document.id)).where(models.Document.tenant_id == tenant_id, models.Document.deleted == False)
    total_docs = (await db.execute(total_docs_query)).scalar() or 0
    
    # Pending Reviews
    pending_query = select(func.count(models.Document.id)).where(models.Document.tenant_id == tenant_id, models.Document.needs_review == True, models.Document.deleted == False)
    pending_reviews = (await db.execute(pending_query)).scalar() or 0
    
    # Avg Confidence
    avg_conf_query = select(func.avg(models.Document.confidence_avg)).where(models.Document.tenant_id == tenant_id, models.Document.confidence_avg != None, models.Document.deleted == False)
    avg_confidence = (await db.execute(avg_conf_query)).scalar() or 0.0
    
    # Total PHI Detected (Count detections)
    total_phi_query = select(func.count(models.PHIDetection.id)).where(models.PHIDetection.tenant_id == tenant_id)
    total_phi = (await db.execute(total_phi_query)).scalar() or 0
    
    # 2. Status Distribution
    status_query = select(models.Document.status, func.count(models.Document.id)).where(models.Document.tenant_id == tenant_id, models.Document.deleted == False).group_by(models.Document.status)
    status_results = (await db.execute(status_query)).all()
    status_distribution = [{"name": s or "Unknown", "value": c} for s, c in status_results]
    
    # 3. Entity Distribution (Top 5)
    entity_query = select(models.PHIDetection.entity_type, func.count(models.PHIDetection.id)).where(models.PHIDetection.tenant_id == tenant_id).group_by(models.PHIDetection.entity_type).order_by(desc(func.count(models.PHIDetection.id))).limit(5)
    entity_results = (await db.execute(entity_query)).all()
    entity_distribution = [{"name": e, "value": c} for e, c in entity_results]
    
    # 4. Activity Timeline (Last 7 days simplified)
    # This acts as a placeholder or simple aggregation by date(created_at)
    activity_timeline = []
    # For MVP simplicity, returning mock timeline or empty list if complicated query needed
    
    return {
        "total_documents": total_docs,
        "total_phi_detected": total_phi,
        "avg_confidence": avg_confidence,
        "pending_reviews": pending_reviews,
        "status_distribution": status_distribution,
        "entity_distribution": entity_distribution,
        "activity_timeline": activity_timeline
    }
