import secrets
from datetime import datetime, timedelta
from typing import Optional
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models.invitation import Invitation
from app.models.user import User
from app.schemas.invitation import InvitationCreate


class InvitationService:
    """Service for managing tenant invitations."""
    
    @staticmethod
    def generate_token() -> str:
        """Generate a secure random token for invitation."""
        return secrets.token_urlsafe(32)
    
    @staticmethod
    async def create_invitation(
        db: AsyncSession,
        email: str,
        role: str,
        created_by_id: UUID,
        expiry_hours: int = 72
    ) -> Invitation:
        """
        Create a new invitation.
        
        Args:
            db: Database session
            email: Email address to invite
            role: Role for the invited user
            created_by_id: ID of the user creating the invitation
            expiry_hours: Hours until invitation expires (default 72)
            
        Returns:
            Created invitation object
        """
        token = InvitationService.generate_token()
        expires_at = datetime.utcnow() + timedelta(hours=expiry_hours)
        
        invitation = Invitation(
            email=email,
            token=token,
            role=role,
            status='PENDING',
            expires_at=expires_at,
            created_by=created_by_id
        )
        
        db.add(invitation)
        await db.commit()
        await db.refresh(invitation)
        
        return invitation
    
    @staticmethod
    async def get_by_token(db: AsyncSession, token: str) -> Optional[Invitation]:
        """Get invitation by token."""
        result = await db.execute(
            select(Invitation).where(Invitation.token == token)
        )
        return result.scalar_one_or_none()
    
    @staticmethod
    async def validate_invitation(db: AsyncSession, token: str) -> tuple[bool, Optional[str], Optional[Invitation]]:
        """
        Validate an invitation token.
        
        Returns:
            Tuple of (is_valid, error_message, invitation)
        """
        invitation = await InvitationService.get_by_token(db, token)
        
        if not invitation:
            return False, "Invalid invitation token", None
        
        if invitation.status != 'PENDING':
            return False, f"Invitation has already been {invitation.status.lower()}", None
        
        if datetime.utcnow() > invitation.expires_at.replace(tzinfo=None):
            invitation.status = 'EXPIRED'
            await db.commit()
            return False, "Invitation has expired", None
        
        return True, None, invitation
    
    @staticmethod
    async def accept_invitation(db: AsyncSession, invitation: Invitation) -> None:
        """Mark invitation as accepted."""
        invitation.status = 'ACCEPTED'
        await db.commit()
    
    @staticmethod
    async def cancel_invitation(db: AsyncSession, invitation: Invitation) -> None:
        """Mark invitation as cancelled."""
        invitation.status = 'CANCELLED'
        await db.commit()
    
    @staticmethod
    async def get_pending_invitations(db: AsyncSession, skip: int = 0, limit: int = 100):
        """Get all pending invitations."""
        result = await db.execute(
            select(Invitation)
            .where(Invitation.status == 'PENDING')
            .offset(skip)
            .limit(limit)
            .order_by(Invitation.created_at.desc())
        )
        return result.scalars().all()
