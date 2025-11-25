from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app import crud
from app.db.session import get_session
from app.models.pull_request import PullRequest as PullRequestModel
from app.models.user import User as UserModel
from app.schemas.exception import AppError, Error, ErrorCode, ErrorResponse
from app.schemas.pull_request import PullRequestShort, PullRequestShortResponse
from app.schemas.user import MassDeactivateRequest, MassDeactivateResponse, SetIsActiveRequest, User, UserResponse

router = APIRouter(prefix="/users", tags=["Users"])
USER_NOT_FOUND_ERROR = ErrorResponse(error=Error(code=ErrorCode.NOT_FOUND, message="user_id not found"))


@router.post(
    "/setIsActive",
    status_code=status.HTTP_200_OK,
    response_model=UserResponse,
    summary="Установить флаг активности пользователя",
    responses={
        404: {
            "model": ErrorResponse,
            "description": "User not found",
            "content": {"application/json": {"example": USER_NOT_FOUND_ERROR.model_dump()}},
        }
    },
)
async def set_is_active(
    payload: SetIsActiveRequest,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> UserResponse:
    user_id = payload.user_id
    is_active = payload.is_active
    user = await session.get(UserModel, user_id)
    if user is None:
        raise AppError(USER_NOT_FOUND_ERROR, status.HTTP_404_NOT_FOUND)

    user.is_active = is_active
    await session.commit()
    await session.refresh(user)

    return UserResponse(
        user=User(
            user_id=user.id,
            username=user.username,
            team_name=user.team_name,
            is_active=user.is_active,
        ),
    )


@router.get(
    "/getReview",
    status_code=status.HTTP_200_OK,
    response_model=PullRequestShortResponse,
    summary="Получить PR'ы, где пользователь назначен ревьювером",
    responses={
        404: {
            "model": ErrorResponse,
            "description": "User not found",
            "content": {"application/json": {"example": USER_NOT_FOUND_ERROR.model_dump()}},
        }
    },
)
async def get_review(
    user_id: str,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> PullRequestShortResponse:
    user = await session.get(UserModel, user_id)
    if user is None:
        raise AppError(USER_NOT_FOUND_ERROR, status.HTTP_404_NOT_FOUND)

    statement = select(PullRequestModel).where(PullRequestModel.reviewers.contains([user_id]))
    pull_requests = list(await session.scalars(statement))

    return PullRequestShortResponse(
        user_id=user.id,
        pull_requests=[
            PullRequestShort(
                pull_request_id=pr.id,
                pull_request_name=pr.name,
                author_id=pr.author_id,
                status=pr.status,
            )
            for pr in pull_requests
        ],
    )


@router.post(
    "/MassDeactivate",
    status_code=status.HTTP_200_OK,
    response_model=MassDeactivateResponse,
    summary="Массово деактивировать пользователей команды и безопасно переназначить открытые PR",
)
async def mass_deactivate(
    payload: MassDeactivateRequest,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> MassDeactivateResponse:
    affected = await crud.mass_deactivate_and_reassign(session, payload)

    return MassDeactivateResponse(affected_prs=affected)
