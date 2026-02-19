from typing import Optional, List
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime

from app.crud.base import CRUDBase
from app.models.invitation import Invitation
from app.schemas.invitation import InvitationCreate, InvitationUpdate


class CRUDInvitation(CRUDBase[Invitation, InvitationCreate, InvitationUpdate]):
    async def get_by_token(self, db: AsyncSession, *, token: str) -> Optional[Invitation]:
        """Get invitation by token."""
        result = await db.execute(
            select(Invitation).where(Invitation.token == token)
        )
        return result.scalar_one_or_none()
    
    async def get_by_email(self, db: AsyncSession, *, email: str) -> Optional[Invitation]:
        """Get invitation by email."""
        result = await db.execute(
            select(Invitation)
            .where(Invitation.email == email)
            .where(Invitation.status == 'PENDING')
            .order_by(Invitation.created_at.desc())
        )
        return result.scalar_one_or_none()
    
    async def get_pending(
        self,
        db: AsyncSession,
        *,
        skip: int = 0,
        limit: int = 100
    ) -> List[Invitation]:
        """Get all pending invitations."""
        result = await db.execute(
            select(Invitation)
            .where(Invitation.status == 'PENDING')
            .offset(skip)
            .limit(limit)
            .order_by(Invitation.created_at.desc())
        )
        return list(result.scalars().all())
    
    async def get_all_invitations(
        self,
        db: AsyncSession,
        *,
        skip: int = 0,
        limit: int = 100
    ) -> List[Invitation]:
        """Get all invitations (any status)."""
        result = await db.execute(
            select(Invitation)
            .offset(skip)
            .limit(limit)
            .order_by(Invitation.created_at.desc())
        )
        return list(result.scalars().all())
    
    async def update_status(
        self,
        db: AsyncSession,
        *,
        db_obj: Invitation,
        status: str
    ) -> Invitation:
        """Update invitation status."""
        db_obj.status = status
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj


invitation = CRUDInvitation(Invitation)
