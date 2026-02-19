from typing import Any, List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app import crud, schemas
from app.api import deps
from app.models.user import User, UserRole

router = APIRouter()

@router.get("/", response_model=List[schemas.AuditLog])
async def list_audit_logs(
    *,
    db: AsyncSession = Depends(deps.get_db),
    skip: int = 0,
    limit: int = 100,
    action: Optional[str] = None,
    current_user: User = Depends(deps.require_roles([UserRole.ADMIN, UserRole.SUPER_ADMIN]))
) -> Any:
    """
    List audit logs. Admin only.
    """
    logs = await crud.audit_log.get_multi_by_tenant(
        db=db, 
        tenant_id=current_user.tenant_id, 
        skip=skip, 
        limit=limit,
        action=action
    )
    return logs
