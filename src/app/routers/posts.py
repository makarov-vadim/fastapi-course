from fastapi import status, HTTPException, APIRouter

from ..dependencies import PostsRepositoryDep, CurrentUserDep, PaginationDep
from ..schemas import (
    PostCreateSchema, PostResponseSchema, PostVoteResponseSchema, PostsVoteResponseSchema,
)


router = APIRouter(
    prefix="/posts",
    tags=["Posts"],
)

@router.get(
    "/",
    response_model=PostsVoteResponseSchema,
)
async def get_posts(
        repo: PostsRepositoryDep,
        current_user: CurrentUserDep,
        pagination: PaginationDep
):
    posts_orm = await repo.find_all(pagination)
    posts_data = [
        {
            "post": post_orm,
            "vote_count": post_orm.vote_count
        }
        for post_orm in posts_orm
    ]
    return posts_data


@router.get(
    "/{post_id}",
    response_model=PostVoteResponseSchema
)
async def get_post(
    post_id: int,
    repo: PostsRepositoryDep,
    current_user: CurrentUserDep
):
    post_orm = await repo.find_one(post_id)

    if post_orm is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Post with id = {post_id} was not found"
        )

    return {
        "post": post_orm,
        "vote_count": post_orm.vote_count
    }


@router.post(
    "/",
    status_code=status.HTTP_201_CREATED,
    response_model=PostResponseSchema,
)
async def create_post(
    post: PostCreateSchema,
    repo: PostsRepositoryDep,
    current_user: CurrentUserDep
):
    return await repo.add_one(
        user_id=current_user.id,
        post=post
    )


@router.delete("/{post_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_post(
    post_id: int,
    repo: PostsRepositoryDep,
    current_user: CurrentUserDep
):
    post_orm = await repo.find_one(post_id)

    if post_orm is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Post with id = {post_id} was not found"
        )

    if post_orm.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to delete this post"
        )

    await repo.delete(post_orm)


@router.put(
    "/{post_id}",
    status_code=status.HTTP_201_CREATED,
    response_model=PostResponseSchema
)
async def update_post(
    post_id: int,
    updated_post: PostCreateSchema,
    repo: PostsRepositoryDep,
    current_user: CurrentUserDep
):
    post_orm = await repo.find_one(post_id)

    if post_orm is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Post with id = {post_id} was not found"
        )

    if post_orm.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update this post"
        )

    return await repo.update(post_orm, updated_post)
