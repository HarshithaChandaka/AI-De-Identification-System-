from datetime import timedelta
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.api import deps
from app.core import security
from app.core.config import settings
from app.models.user import User
from app.schemas.token import Token

router = APIRouter()

@router.post("/login", response_model=Token)
async def login_access_token(
    db: AsyncSession = Depends(deps.get_db),
    form_data: OAuth2PasswordRequestForm = Depends()
) -> Any:
    """
    OAuth2 compatible token login, get an access token for future requests
    """
    # Find user by email
    stmt = select(User).where(User.email == form_data.username) 
    result = await db.execute(stmt)
    user = result.scalars().first()

    # Validate user and password
    if not user or not security.verify_password(form_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="Incorrect email or password"
        )
        
    if user.deleted:
        raise HTTPException(status_code=400, detail="Inactive user")
        
    # Create access token
    access_token_expires = timedelta(minutes=settings.JWT_EXPIRATION_MINUTES)
    access_token = security.create_access_token(
        user.id,
        extra_claims={
            "user_id": str(user.id),
            "tenant_id": str(user.tenant_id),
            "role": user.role,
            "sub": user.email
        }
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
    }
