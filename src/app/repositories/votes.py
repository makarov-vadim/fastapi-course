from sqlalchemy.ext.asyncio import AsyncSession

from ..models import VoteORMModel, PostORMModel
from ..schemas import VoteCreateSchema


class VotesRepository:
    def __init__(self, db: AsyncSession):
        self.db = db


    async def get_post(self, post_id: int) -> PostORMModel | None:
        """Проверяет, существует ли пост."""
        return await self.db.get(PostORMModel, post_id)


    async def find_one(self, post_id: int, user_id: int) -> VoteORMModel | None:
        """Ищет голос пользователя за конкретный пост."""
        return await self.db.get(VoteORMModel, (post_id, user_id))


    async def add_one(self, vote_data: VoteCreateSchema, user_id: int) -> VoteORMModel:
        """Создает новый голос."""
        new_vote = VoteORMModel(
            post_id=vote_data.post_id,
            user_id=user_id
        )
        self.db.add(new_vote)

        try:
            await self.db.commit()
        except Exception:
            await self.db.rollback()
            raise

        await self.db.refresh(new_vote)
        return new_vote


    async def delete(self, vote_orm: VoteORMModel) -> None:
        """Удаляет голос."""
        await self.db.delete(vote_orm)

        try:
            await self.db.commit()
        except Exception:
            await self.db.rollback()
            raise
