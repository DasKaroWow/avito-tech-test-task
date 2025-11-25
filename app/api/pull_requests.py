from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app import crud
from app.db.session import get_session
from app.models.pull_request import PullRequest as PullRequestModel
from app.models.user import User as UserModel
from app.schemas.exception import AppError, Error, ErrorCode, ErrorResponse
from app.schemas.pull_request import (
    PullRequestCreateRequest,
    PullRequestMergeRequest,
    PullRequestReassignRequest,
    PullRequestReassignResponse,
    PullRequestResponse,
    Status,
)

router = APIRouter(prefix="/pullRequest", tags=["PullRequests"])
AUTHOR_NOT_FOUND_ERROR = ErrorResponse(error=Error(code=ErrorCode.NOT_FOUND, message="author_id not found"))
PR_ALREADY_EXISTS_ERROR = ErrorResponse(error=Error(code=ErrorCode.PR_EXISTS, message="PR id is already exists"))
PR_NOT_FOUND_ERROR = ErrorResponse(error=Error(code=ErrorCode.NOT_FOUND, message="PR id not found"))
PR_OR_AUTHOR_NOT_FOUND_ERROR = ErrorResponse(error=Error(code=ErrorCode.NOT_FOUND, message="PR or author id not found"))
CANT_CHANGE_AFTER_MERGE_ERROR = ErrorResponse(
    error=Error(code=ErrorCode.PR_MERGED, message="cannot reassign on merged PR")
)
USER_IS_NOT_REVIEWER_ERROR = ErrorResponse(
    error=Error(code=ErrorCode.NOT_ASSIGNED, message="reviewer is not assigned to this PR")
)
NO_AVAILABLE_USERS_ERROR = ErrorResponse(
    error=Error(code=ErrorCode.NO_CANDIDATE, message="no active replacement candidate in team")
)


@router.post(
    "/create",
    status_code=status.HTTP_201_CREATED,
    response_model=PullRequestResponse,
    summary="Создать PR и автоматически назначить до 2 ревьюверов из команды автора",
    responses={
        404: {
            "model": ErrorResponse,
            "description": "Author not found",
            "content": {"application/json": {"example": AUTHOR_NOT_FOUND_ERROR.model_dump()}},
        },
        409: {
            "model": ErrorResponse,
            "description": "PR already exists",
            "content": {"application/json": {"example": PR_ALREADY_EXISTS_ERROR.model_dump()}},
        },
    },
)
async def create(
    payload: PullRequestCreateRequest,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> PullRequestResponse:
    author = await session.get(UserModel, payload.author_id)
    if author is None:
        raise AppError(AUTHOR_NOT_FOUND_ERROR, status.HTTP_404_NOT_FOUND)

    pull_request = await session.get(PullRequestModel, payload.pull_request_id)
    if pull_request is not None:
        raise AppError(PR_ALREADY_EXISTS_ERROR, status.HTTP_409_CONFLICT)

    pull_request = await crud.create_pr_entity(session, author, payload)

    return crud.pr_to_schema(pull_request)


@router.post(
    "/merge",
    status_code=status.HTTP_200_OK,
    response_model=PullRequestResponse,
    summary="Пометить PR как MERGED (идемпотентная операция)",
    responses={
        404: {
            "model": ErrorResponse,
            "description": "PR not found",
            "content": {"application/json": {"example": PR_NOT_FOUND_ERROR.model_dump()}},
        },
    },
)
async def merge(
    payload: PullRequestMergeRequest,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> PullRequestResponse:
    pull_request_id = payload.pull_request_id
    pull_request = await session.get(PullRequestModel, pull_request_id)
    if pull_request is None:
        raise AppError(PR_NOT_FOUND_ERROR, status.HTTP_404_NOT_FOUND)

    if pull_request.status == Status.MERGED:
        return crud.pr_to_schema(pull_request)

    pull_request.status = Status.MERGED
    pull_request.merged_at = datetime.now()  # noqa: DTZ005

    await session.commit()
    await session.refresh(pull_request)

    return crud.pr_to_schema(pull_request)


@router.post(
    "/reassign",
    status_code=status.HTTP_200_OK,
    response_model=PullRequestResponse,
    summary="Переназначить конкретного ревьювера на другого из его команды",
    responses={
        404: {
            "model": ErrorResponse,
            "description": "PR or author not found",
            "content": {"application/json": {"example": PR_OR_AUTHOR_NOT_FOUND_ERROR.model_dump()}},
        },
        409: {
            "model": ErrorResponse,
            "description": "Rannot reassign on merged PR",
            "content": {"application/json": {"example": CANT_CHANGE_AFTER_MERGE_ERROR.model_dump()}},
        },
    },
)
async def reassign(
    payload: PullRequestReassignRequest,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> PullRequestResponse:
    pull_request_id = payload.pull_request_id
    old_user_id = payload.old_user_id

    pull_request = await session.get(PullRequestModel, pull_request_id)
    old_user = await session.get(UserModel, old_user_id)
    if pull_request is None or old_user is None:
        raise AppError(PR_OR_AUTHOR_NOT_FOUND_ERROR, status.HTTP_404_NOT_FOUND)

    if pull_request.status == Status.MERGED:
        raise AppError(CANT_CHANGE_AFTER_MERGE_ERROR, status.HTTP_409_CONFLICT)

    if old_user_id not in pull_request.reviewers:
        raise AppError(USER_IS_NOT_REVIEWER_ERROR, status.HTTP_409_CONFLICT)

    new_user = await crud.random_replace(session, old_user, pull_request.reviewers)
    if new_user is None:
        raise AppError(NO_AVAILABLE_USERS_ERROR, status.HTTP_409_CONFLICT)

    pull_request.reviewers.remove(old_user_id)
    pull_request.reviewers.append(new_user.id)

    await session.commit()
    await session.refresh(pull_request)

    return PullRequestReassignResponse(pr=crud.pr_to_schema(pull_request).pr, replaced_by=new_user.id)
