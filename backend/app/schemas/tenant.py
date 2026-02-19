from typing import Optional
from uuid import UUID
from datetime import datetime
from pydantic import BaseModel, EmailStr

# Shared properties
class TenantBase(BaseModel):
    hospital_name: str
    subdomain: str
    logo_url: Optional[str] = None
    compliance_email: Optional[EmailStr] = None

# Properties to receive on tenant creation
class TenantCreate(TenantBase):
    admin_email: EmailStr
    admin_password: str
    admin_first_name: Optional[str] = None
    admin_last_name: Optional[str] = None

# Properties to receive on tenant update
class TenantUpdate(BaseModel):
    hospital_name: Optional[str] = None
    logo_url: Optional[str] = None
    compliance_email: Optional[EmailStr] = None

# Properties shared by models stored in DB
class TenantInDBBase(TenantBase):
    id: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# Properties to return to client
class Tenant(TenantInDBBase):
    pass
