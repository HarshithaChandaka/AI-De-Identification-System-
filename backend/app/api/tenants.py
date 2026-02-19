from typing import Any, List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import EmailStr

from app import crud, schemas
from app.api import deps
from app.models.user import User, UserRole
from app.models.tenant import Tenant
# from app.utils import send_email

router = APIRouter()

@router.post("/register", response_model=schemas.Tenant)
async def register_tenant(
    *,
    db: AsyncSession = Depends(deps.get_db),
    tenant_in: schemas.TenantCreate,
    current_user: User = Depends(deps.require_roles([UserRole.SUPER_ADMIN]))
) -> Any:
    """
    Register a new tenant. Requires Super Admin privileges.
    """
    tenant = await crud.tenant.get_by_subdomain(db, subdomain=tenant_in.subdomain)
    if tenant:
        raise HTTPException(
            status_code=400,
            detail="The tenant with this subdomain already exists in the system.",
        )
        
    user = await crud.user.get_by_email(db, email=tenant_in.admin_email)
    if user:
        raise HTTPException(
            status_code=400,
            detail="The user with this email already exists in the system.",
        )
        
    # Create tenant
    tenant = await crud.tenant.create(db=db, obj_in=tenant_in, tenant_id=None) # type: ignore
    
    # Create admin user
    user_in = schemas.UserCreate(
        email=tenant_in.admin_email,
        password=tenant_in.admin_password,
        role=UserRole.ADMIN,
        first_name=tenant_in.admin_first_name,
        last_name=tenant_in.admin_last_name
    )
    await crud.user.create(db=db, obj_in=user_in, tenant_id=tenant.id)
    
    return tenant

@router.get("/me", response_model=schemas.Tenant)
async def get_tenant_me(
    db: AsyncSession = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_active_user)
) -> Any:
    """
    Get current tenant information.
    """
    tenant = await crud.tenant.get(db=db, id=current_user.tenant_id, tenant_id=current_user.tenant_id)
    return tenant

@router.patch("/me", response_model=schemas.Tenant)
async def update_tenant_me(
    *,
    db: AsyncSession = Depends(deps.get_db),
    tenant_in: schemas.TenantUpdate,
    current_user: User = Depends(deps.require_roles([UserRole.ADMIN]))
) -> Any:
    """
    Update current tenant. Admin only.
    """
    tenant = await crud.tenant.get(db=db, id=current_user.tenant_id, tenant_id=current_user.tenant_id)
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant not found")
        
    tenant = await crud.tenant.update(db=db, db_obj=tenant, obj_in=tenant_in, user_id=current_user.id)
    return tenant

@router.post("/invite", response_model=schemas.Invitation)
async def invite_tenant(
    *,
    db: AsyncSession = Depends(deps.get_db),
    invitation_in: schemas.InvitationCreate,
    current_user: User = Depends(deps.require_roles([UserRole.SUPER_ADMIN]))
) -> Any:
    """
    Invite a new tenant (hospital). Super Admin only.
    Creates an invitation and sends an email with registration link.
    """
    from app.services.invitation import InvitationService
    from app.services.email import email_service
    
    # Check if user already exists
    existing_user = await crud.user.get_by_email(db, email=invitation_in.email)
    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="A user with this email already exists in the system.",
        )
    
    # Check if there's already a pending invitation
    existing_invitation = await crud.invitation.get_by_email(db, email=invitation_in.email)
    if existing_invitation:
        raise HTTPException(
            status_code=400,
            detail="There is already a pending invitation for this email.",
        )
    
    # Create invitation
    invitation = await InvitationService.create_invitation(
        db=db,
        email=invitation_in.email,
        role=invitation_in.role,
        created_by_id=current_user.id
    )
    
    # Send invitation email
    inviter_name = f"{current_user.first_name} {current_user.last_name}".strip() or current_user.email
    email_sent = email_service.send_invitation_email(
        to_email=invitation.email,
        hospital_name="MediDeID Platform",  # Will be filled during registration
        token=invitation.token,
        inviter_name=inviter_name
    )
    
    if not email_sent:
        # Log warning but don't fail the request
        # In production, you might want to queue this for retry
        pass
    
    return invitation

@router.get("/invitations", response_model=List[schemas.Invitation])
async def list_invitations(
    db: AsyncSession = Depends(deps.get_db),
    skip: int = 0,
    limit: int = 100,
    status: str = None,
    current_user: User = Depends(deps.require_roles([UserRole.SUPER_ADMIN]))
) -> Any:
    """
    List all invitations. Super Admin only.
    """
    if status == "PENDING":
        invitations = await crud.invitation.get_pending(db, skip=skip, limit=limit)
    else:
        invitations = await crud.invitation.get_all_invitations(db, skip=skip, limit=limit)
    return invitations

@router.delete("/invitations/{invitation_id}")
async def cancel_invitation(
    *,
    db: AsyncSession = Depends(deps.get_db),
    invitation_id: str,
    current_user: User = Depends(deps.require_roles([UserRole.SUPER_ADMIN]))
) -> Any:
    """
    Cancel a pending invitation. Super Admin only.
    """
    from uuid import UUID
    from app.services.invitation import InvitationService
    
    try:
        invitation_uuid = UUID(invitation_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid invitation ID format")
    
    invitation = await crud.invitation.get(db, id=invitation_uuid, tenant_id=None)  # type: ignore
    if not invitation:
        raise HTTPException(status_code=404, detail="Invitation not found")
    
    if invitation.status != 'PENDING':
        raise HTTPException(
            status_code=400,
            detail=f"Cannot cancel invitation with status: {invitation.status}"
        )
    
    await InvitationService.cancel_invitation(db, invitation)
    
    return {"message": "Invitation cancelled successfully"}

@router.get("/", response_model=List[schemas.Tenant])
async def list_tenants(
    db: AsyncSession = Depends(deps.get_db),
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(deps.require_roles([UserRole.SUPER_ADMIN]))
) -> Any:
    """
    List all tenants. Super Admin only.
    """
    tenants = await crud.tenant.get_multi(db, skip=skip, limit=limit, tenant_id=None)  # type: ignore
    return tenants
