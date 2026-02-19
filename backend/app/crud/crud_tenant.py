from typing import Any, Optional
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.crud.base import CRUDBase
from app.models.tenant import Tenant
from app.schemas.tenant import TenantCreate, TenantUpdate

class CRUDTenant(CRUDBase[Tenant, TenantCreate, TenantUpdate]):
    async def get(self, db: AsyncSession, id: Any, tenant_id: UUID = None) -> Optional[Tenant]:
        """Get tenant by id (tenant_id ignored; Tenant has no tenant_id column)."""
        query = select(Tenant).where(Tenant.id == id, Tenant.deleted == False)
        result = await db.execute(query)
        return result.scalars().first()

    async def create(
        self, db: AsyncSession, *, obj_in: TenantCreate, tenant_id: UUID = None
    ) -> Tenant:
        """Create tenant from TenantCreate (only tenant fields; no admin_*)."""
        db_obj = Tenant(
            hospital_name=obj_in.hospital_name,
            subdomain=obj_in.subdomain,
            logo_url=obj_in.logo_url,
            compliance_email=obj_in.compliance_email,
        )
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj

    async def get_by_subdomain(self, db: AsyncSession, *, subdomain: str) -> Optional[Tenant]:
        query = select(Tenant).where(Tenant.subdomain == subdomain)
        result = await db.execute(query)
        return result.scalars().first()

tenant = CRUDTenant(Tenant)
