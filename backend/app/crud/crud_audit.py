from typing import List, Optional, Any
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc

from app.crud.base import CRUDBase
from app.models.audit_log import AuditLog
from app.schemas.audit import AuditLogCreate

class CRUDAuditLog(CRUDBase[AuditLog, AuditLogCreate, AuditLogCreate]): # using same schema for update as create since immutable
    async def get_multi_by_tenant(
        self, 
        db: AsyncSession, 
        *, 
        tenant_id: UUID, 
        skip: int = 0, 
        limit: int = 100,
        action: Optional[str] = None
    ) -> List[AuditLog]:
        query = select(AuditLog).where(AuditLog.tenant_id == tenant_id)
        if action:
            query = query.where(AuditLog.action == action)
        
        query = query.order_by(desc(AuditLog.created_at)).offset(skip).limit(limit)
        result = await db.execute(query)
        return result.scalars().all()

audit_log = CRUDAuditLog(AuditLog)
