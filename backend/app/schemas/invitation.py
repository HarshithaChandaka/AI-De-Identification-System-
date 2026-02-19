from typing import Optional
from uuid import UUID
from datetime import datetime
from pydantic import BaseModel, EmailStr

class InvitationBase(BaseModel):
    email: EmailStr
    role: str

class InvitationCreate(InvitationBase):
    pass

class InvitationUpdate(BaseModel):
    status: Optional[str] = None

class InvitationInDBBase(InvitationBase):
    id: UUID
    token: str
    status: str
    expires_at: datetime
    created_at: datetime
    created_by: Optional[UUID]

    class Config:
        from_attributes = True

class Invitation(InvitationInDBBase):
    pass
