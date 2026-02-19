from typing import Any, Dict, Optional, Union
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core import security
from app.crud.base import CRUDBase
from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate

class CRUDUser(CRUDBase[User, UserCreate, UserUpdate]):
    async def get_by_email(self, db: AsyncSession, *, email: str) -> Optional[User]:
        query = select(User).where(User.email == email)
        result = await db.execute(query)
        return result.scalars().first()

    async def create(
        self, db: AsyncSession, *, obj_in: UserCreate, tenant_id: UUID, user_id: Optional[UUID] = None
    ) -> User:
        db_obj = User(
            email=obj_in.email,
            password_hash=security.get_password_hash(obj_in.password),
            role=obj_in.role,
            tenant_id=tenant_id
        )
        if obj_in.first_name: db_obj.first_name = obj_in.first_name
        if obj_in.last_name: db_obj.last_name = obj_in.last_name
        if user_id: db_obj.created_by = user_id
        
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj

user = CRUDUser(User)
