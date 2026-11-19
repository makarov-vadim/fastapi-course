from fastapi import status, HTTPException, APIRouter

from ..schemas import TokenSchema
from ..utils import verify_password
from ..oauth2 import create_access_token
from ..dependencies import UsersRepositoryDep, UserCredentialsDep

router = APIRouter(
    tags=["Authentication"]
)

@router.post(
    "/login",
    response_model=TokenSchema,
)
async def login(
    user_credentials: UserCredentialsDep,
    repo: UsersRepositoryDep
):
    # 1. Ищем пользователя через репозиторий
    user_orm = await repo.find_by_email(user_credentials.username)

    # 2. Проверяем, существует ли он
    if user_orm is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid Credentials. Please try again."
        )

    # 3. Проверяем пароль
    if not verify_password(
        plain_password=user_credentials.password,
        hashed_password=user_orm.hashed_password
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid Credentials. Please try again."
        )

    # 4. Генерируем токен
    access_token = create_access_token(
        data={"user_id": user_orm.id}
    )

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }