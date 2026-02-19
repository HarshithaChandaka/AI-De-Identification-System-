# Re-export schema classes so that app.api can use schemas.Tenant, schemas.Document, etc.
from app.schemas.tenant import Tenant, TenantCreate, TenantUpdate
from app.schemas.public import TenantRegistrationResponse
from app.schemas.document import (
    Document,
    DocumentCreate,
    DocumentUpdate,
    DocumentStatus,
    PHIDetection,
    DetectionReview,
)
from app.schemas.auth import Token, UserLogin
from app.schemas.invitation import Invitation, InvitationCreate, InvitationUpdate
from app.schemas.user import User, UserCreate, UserUpdate
from app.schemas.dashboard import DashboardStats
from app.schemas.audit import AuditLog

__all__ = [
    "Tenant",
    "TenantCreate",
    "TenantUpdate",
    "TenantRegistrationResponse",
    "User",
    "UserCreate",
    "UserUpdate",
    "Document",
    "DocumentCreate",
    "DocumentUpdate",
    "DocumentStatus",
    "PHIDetection",
    "DetectionReview",
    "Token",
    "UserLogin",
    "Invitation",
    "InvitationCreate",
    "InvitationUpdate",
    "DashboardStats",
    "AuditLog",
]
