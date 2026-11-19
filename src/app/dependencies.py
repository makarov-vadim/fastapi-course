from typing import Annotated

from fastapi import Depends
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_async_db
from app.models import UserORMModel
from app.oauth2 import get_current_user
from app.repositories.posts import PostsRepository
from app.repositories.users import UsersRepository
from app.repositories.votes import VotesRepository
from app.schemas import PaginationParamsSchema

# --- База ---
DBDep = Annotated[AsyncSession, Depends(get_async_db)]

# --- Репозитории ---
async def get_posts_repository(db: DBDep) -> PostsRepository:
    return PostsRepository(db)

async def get_users_repo(db: DBDep) -> UsersRepository:
    return UsersRepository(db)


async def get_votes_repo(db: DBDep) -> VotesRepository:
    return VotesRepository(db)


PostsRepositoryDep = Annotated[PostsRepository, Depends(get_posts_repository)]
UsersRepositoryDep = Annotated[UsersRepository, Depends(get_users_repo)]
VoteRepositoryDep = Annotated[VotesRepository, Depends(get_votes_repo)]


# --- Пагинация ---
PaginationDep = Annotated[PaginationParamsSchema, Depends(PaginationParamsSchema)]

# --- Пользователь ---
CurrentUserDep = Annotated[UserORMModel, Depends(get_current_user)]
UserCredentialsDep = Annotated[OAuth2PasswordRequestForm, Depends()]