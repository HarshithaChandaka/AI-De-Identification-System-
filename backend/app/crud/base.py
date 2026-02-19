from typing import Any, Dict, Generic, List, Optional, Type, TypeVar, Union
from uuid import UUID

from fastapi import HTTPException
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, delete
from sqlalchemy.sql.expression import true

from app.db.base_class import Base

ModelType = TypeVar("ModelType", bound=Base)
CreateSchemaType = TypeVar("CreateSchemaType", bound=BaseModel)
UpdateSchemaType = TypeVar("UpdateSchemaType", bound=BaseModel)

class CRUDBase(Generic[ModelType, CreateSchemaType, UpdateSchemaType]):
    def __init__(self, model: Type[ModelType]):
        self.model = model

    async def get(self, db: AsyncSession, id: Any, tenant_id: UUID) -> Optional[ModelType]:
        query = select(self.model).where(
            self.model.id == id,
            self.model.tenant_id == tenant_id,
            self.model.deleted == False
        )
        result = await db.execute(query)
        return result.scalars().first()

    async def get_multi(
        self, db: AsyncSession, tenant_id: UUID, skip: int = 0, limit: int = 100
    ) -> List[ModelType]:
        query = select(self.model).where(
            self.model.tenant_id == tenant_id,
            self.model.deleted == False
        ).offset(skip).limit(limit)
        result = await db.execute(query)
        return result.scalars().all()

    async def create(
        self, db: AsyncSession, *, obj_in: CreateSchemaType, tenant_id: UUID, user_id: Optional[UUID] = None
    ) -> ModelType:
        obj_in_data = obj_in.model_dump()
        db_obj = self.model(**obj_in_data, tenant_id=tenant_id)
        if hasattr(db_obj, 'created_by') and user_id:
            db_obj.created_by = user_id
        if hasattr(db_obj, 'uploaded_by') and user_id:
            db_obj.uploaded_by = user_id

        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj

    async def update(
        self,
        db: AsyncSession,
        *,
        db_obj: ModelType,
        obj_in: Union[UpdateSchemaType, Dict[str, Any]],
        user_id: Optional[UUID] = None
    ) -> ModelType:
        obj_data = db_obj.__dict__
        if isinstance(obj_in, dict):
            update_data = obj_in
        else:
            update_data = obj_in.model_dump(exclude_unset=True)
            
        for field in obj_data:
            if field in update_data:
                setattr(db_obj, field, update_data[field])
        
        if hasattr(db_obj, 'updated_by') and user_id:
            db_obj.updated_by = user_id
            
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj

    async def remove(
        self, db: AsyncSession, *, id: UUID, tenant_id: UUID, user_id: Optional[UUID] = None
    ) -> ModelType:
        # Soft delete implementation
        db_obj = await self.get(db, id, tenant_id)
        if not db_obj:
            return None
            
        db_obj.deleted = True
        if hasattr(db_obj, 'updated_by') and user_id:
            db_obj.updated_by = user_id
            
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj
