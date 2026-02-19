from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel, EmailStr

from app import crud, schemas
from app.api import deps
from app.models.user import UserRole
from app.services.invitation import InvitationService


router = APIRouter()


class InvitationValidateResponse(BaseModel):
    """Response for invitation validation."""
    valid: bool
    email: str
    role: str
    message: str = ""


class PublicTenantRegister(BaseModel):
    """Schema for public tenant registration via invitation."""
    token: str
    hospital_name: str
    subdomain: str
    admin_password: str
    admin_first_name: str = ""
    admin_last_name: str = ""
    logo_url: str = ""
    compliance_email: EmailStr = None


@router.get("/invitations/{token}", response_model=InvitationValidateResponse)
async def validate_invitation_token(
    *,
    db: AsyncSession = Depends(deps.get_db),
    token: str
) -> Any:
    """
    Validate an invitation token (public endpoint).
    Returns invitation details if valid.
    """
    is_valid, error_message, invitation = await InvitationService.validate_invitation(db, token)
    
    if not is_valid:
        return InvitationValidateResponse(
            valid=False,
            email="",
            role="",
            message=error_message or "Invalid invitation"
        )
    
    return InvitationValidateResponse(
        valid=True,
        email=invitation.email,
        role=invitation.role,
        message="Invitation is valid"
    )


@router.post("/register", response_model=schemas.TenantRegistrationResponse)
async def register_tenant_public(
    *,
    db: AsyncSession = Depends(deps.get_db),
    registration: PublicTenantRegister
) -> Any:
    """
    Register a new tenant via invitation token (public endpoint).
    This endpoint does not require authentication.
    """
    # Validate invitation
    is_valid, error_message, invitation = await InvitationService.validate_invitation(
        db, registration.token
    )
    
    if not is_valid:
        raise HTTPException(status_code=400, detail=error_message)
    
    # Check if subdomain is already taken
    existing_tenant = await crud.tenant.get_by_subdomain(db, subdomain=registration.subdomain)
    if existing_tenant:
        raise HTTPException(
            status_code=400,
            detail="This subdomain is already taken. Please choose another."
        )
    
    # Check if user already exists (shouldn't happen, but double-check)
    existing_user = await crud.user.get_by_email(db, email=invitation.email)
    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="A user with this email already exists."
        )
    
    # Create tenant
    tenant_in = schemas.TenantCreate(
        hospital_name=registration.hospital_name,
        subdomain=registration.subdomain,
        logo_url=registration.logo_url or None,
        compliance_email=registration.compliance_email,
        admin_email=invitation.email,
        admin_password=registration.admin_password,
        admin_first_name=registration.admin_first_name,
        admin_last_name=registration.admin_last_name
    )
    
    tenant = await crud.tenant.create(db=db, obj_in=tenant_in, tenant_id=None)  # type: ignore
    
    # Create admin user
    user_in = schemas.UserCreate(
        email=invitation.email,
        password=registration.admin_password,
        role=UserRole.ADMIN,
        first_name=registration.admin_first_name,
        last_name=registration.admin_last_name
    )
    user = await crud.user.create(db=db, obj_in=user_in, tenant_id=tenant.id)
    
    # Mark invitation as accepted
    await InvitationService.accept_invitation(db, invitation)
    
    # Create access token
    from app.core import security
    from datetime import timedelta
    from app.core.config import settings
    
    access_token_expires = timedelta(minutes=settings.JWT_EXPIRATION_MINUTES)
    access_token = security.create_access_token(
        data={
            "sub": str(user.id),
            "user_id": str(user.id),
            "tenant_id": str(tenant.id),
            "role": user.role
        },
        expires_delta=access_token_expires
    )
    
    return {
        "tenant": tenant,
        "token": {
            "access_token": access_token,
            "token_type": "bearer"
        },
        "user": user
    }
