from fastapi import status, HTTPException, APIRouter

from sqlalchemy.exc import IntegrityError

from ..dependencies import UsersRepositoryDep, CurrentUserDep
from ..schemas import (
    UserCreateSchema, UserDataSchema, UserResponseSchema
)
from ..utils import get_password_hash


router = APIRouter(
    prefix="/users",
    tags=["Users"],
)


@router.post("/", status_code=status.HTTP_201_CREATED, response_model=UserResponseSchema)
async def create_user(
        user: UserCreateSchema,
        repo: UsersRepositoryDep,
):
    user_data = UserDataSchema(
        email=user.email,
        hashed_password=get_password_hash(user.password)
    )

    try:
        user_orm = await repo.add_one(user_data)
    except IntegrityError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="User with this email already exists"
        )

    return user_orm


@router.get("/{user_id}", response_model=UserResponseSchema)
async def get_user(
        user_id: int,
        repo: UsersRepositoryDep,
        current_user: CurrentUserDep
):
    user_orm = await repo.find_one(user_id)

    if user_orm is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with id = {user_id} was not found"
        )
    return user_orm
