from pydantic import BaseModel
from app.schemas.tenant import Tenant
from app.schemas.token import Token
from app.schemas.user import User

class TenantRegistrationResponse(BaseModel):
    tenant: Tenant
    token: Token
    user: User
