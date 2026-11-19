from typing import Sequence

from sqlalchemy.orm import with_expression

from app.models import PostORMModel, VoteORMModel
from app.schemas import PostCreateSchema, PaginationParamsSchema
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func


class PostsRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def add_one(
        self,
        user_id: int,
        post: PostCreateSchema
    ) -> PostORMModel:

        post_orm = PostORMModel(user_id=user_id, **post.model_dump())
        self.db.add(post_orm)

        try:
            await self.db.commit()
        except Exception:
            await self.db.rollback()
            raise

        await self.db.refresh(post_orm)
        return post_orm


    async def find_all(
        self,
        pagination: PaginationParamsSchema
    ) -> Sequence[PostORMModel]:
        stmt = select(PostORMModel)

        stmt = stmt.options(
            with_expression(
                PostORMModel.vote_count,
                select(func.count(VoteORMModel.post_id))
                .where(VoteORMModel.post_id == PostORMModel.id)
                .correlate_except(VoteORMModel)
                .scalar_subquery()
            )
        )

        if pagination.search:
            stmt = stmt.where(PostORMModel.title.contains(pagination.search))

        stmt = stmt.limit(pagination.limit).offset(pagination.offset)

        result = await self.db.execute(stmt)
        return result.scalars().all()


    async def find_one(
        self,
        post_id: int
    ) -> PostORMModel | None:
        stmt = (
            select(PostORMModel)
            .where(PostORMModel.id == post_id)
            .options(
                with_expression(
                    PostORMModel.vote_count,
                    select(func.count(VoteORMModel.post_id))
                    .where(VoteORMModel.post_id == PostORMModel.id)
                    .correlate_except(VoteORMModel)
                    .scalar_subquery()
                )
            )
        )

        result = await self.db.execute(stmt)
        return result.scalars().first()


    async def delete(
        self,
        post_orm: PostORMModel
    ) -> None:
        await self.db.delete(post_orm)

        try:
            await self.db.commit()
        except Exception:
            await self.db.rollback()
            raise


    async def update(
        self,
        post_orm: PostORMModel,
        update_data: PostCreateSchema
    ) -> PostORMModel:
        for field, value in update_data.model_dump().items():
            setattr(post_orm, field, value)

        try:
            await self.db.commit()
        except Exception:
            await self.db.rollback()
            raise

        await self.db.refresh(post_orm)
        return post_orm