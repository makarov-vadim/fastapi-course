from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from ..models import UserORMModel
from ..schemas import UserDataSchema
from ..utils import get_password_hash


class UsersRepository:
    def __init__(self, db: AsyncSession):
        self.db = db


    async def add_one(self, user_data: UserDataSchema) -> UserORMModel:
        user_orm = UserORMModel(**user_data.model_dump())
        self.db.add(user_orm)

        try:
            await self.db.commit()
        except IntegrityError:
            await self.db.rollback()
            # Пробрасываем IntegrityError, чтобы эндпоинт сам решил, как на него реагировать (409)
            raise
        except Exception:
            await self.db.rollback()
            raise

        await self.db.refresh(user_orm)
        return user_orm


    async def find_one(self, user_id: int) -> UserORMModel | None:
        stmt = select(UserORMModel).where(UserORMModel.id == user_id)
        result = await self.db.execute(stmt)
        return result.scalars().first()


    async def find_by_email(self, email: str) -> UserORMModel | None:
        stmt = select(UserORMModel).where(UserORMModel.email == email)
        result = await self.db.execute(stmt)
        return result.scalars().first()
