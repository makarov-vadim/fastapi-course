from fastapi import status, HTTPException, APIRouter

from ..schemas import VoteCreateSchema, VoteResponseSchema
from ..dependencies import VoteRepositoryDep, CurrentUserDep

router = APIRouter(
    prefix="/vote",
    tags=["vote"],
)

@router.post(
    "/",
    status_code=status.HTTP_201_CREATED,
    response_model=VoteResponseSchema,
)
async def create_vote(
    vote: VoteCreateSchema,
    repo: VoteRepositoryDep,
    current_user: CurrentUserDep
):
    # 1. Проверяем пост
    post_orm = await repo.get_post(vote.post_id)
    if post_orm is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Post with id = {vote.post_id} was not found",
        )

    # 2. Проверяем, не голосовал ли уже
    existing_vote = await repo.find_one(vote.post_id, current_user.id)
    if existing_vote:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"User {current_user.id} has already liked post {vote.post_id}"
        )

    # 3. Создаем голос
    return await repo.add_one(vote, current_user.id)


@router.delete(
    "/{post_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
async def delete_vote(
    post_id: int,
    repo: VoteRepositoryDep,
    current_user: CurrentUserDep
):
    # 1. Ищем голос
    vote_orm = await repo.find_one(post_id, current_user.id)

    # 2. Проверяем
    if vote_orm is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Vote for post {post_id} was not found"
        )

    # 3. Удаляем
    await repo.delete(vote_orm)