from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select

from app.core.config import settings
from app.api import auth, tenants, documents, audit, dashboard, public
from app.database import engine, SessionLocal
from app.db.base_class import Base
from app import models  # noqa: F401 - register all models with Base.metadata
from app.models.tenant import Tenant
from app.models.user import User
from app.models.user import UserRole
from app.core import security


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create DB tables on startup
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    # Seed: default tenant + super admin if none exist
    async with SessionLocal() as db:
        result = await db.execute(select(Tenant).where(Tenant.deleted == False).limit(1))
        first_tenant = result.scalars().first()
        if first_tenant is None:
            tenant = Tenant(
                hospital_name="Default Hospital",
                subdomain="default",
            )
            db.add(tenant)
            await db.commit()
            await db.refresh(tenant)
            first_tenant = tenant
        # Ensure default admin user exists (idempotent)
        user_result = await db.execute(select(User).where(User.email == "admin@example.com").limit(1))
        if user_result.scalars().first() is None:
            admin = User(
                email="admin@example.com",
                password_hash=security.get_password_hash("admin123"),
                role=UserRole.SUPER_ADMIN.value,
                first_name="Super",
                last_name="Admin",
                tenant_id=first_tenant.id,
            )
            db.add(admin)
            await db.commit()

    yield
    await engine.dispose()


app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url="/api/openapi.json",
    lifespan=lifespan,
)

# Set all CORS enabled origins
if settings.BACKEND_CORS_ORIGINS:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[str(origin) for origin in settings.BACKEND_CORS_ORIGINS],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

app.include_router(auth.router, prefix="/api/auth", tags=["auth"])
app.include_router(public.router, prefix="/api/public", tags=["public"])
app.include_router(tenants.router, prefix="/api/tenants", tags=["tenants"])
app.include_router(documents.router, prefix="/api/documents", tags=["documents"])
app.include_router(audit.router, prefix="/api/audit-logs", tags=["audit"])
app.include_router(dashboard.router, prefix="/api/dashboard", tags=["dashboard"])

@app.get("/")
def root():
    return {"message": "Welcome to Medical De-ID System API"}

@app.get("/health")
def health_check():
    return {"status": "ok"}
