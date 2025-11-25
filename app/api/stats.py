from collections import defaultdict
from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session
from app.models.pull_request import PullRequest as PullRequestModel
from app.schemas.pull_request import Status
from app.schemas.statistics import Statistics, StatisticsResponse

router = APIRouter(prefix="/stats", tags=["Stats"])


@router.get(
    "/stats",
    status_code=status.HTTP_200_OK,
    response_model=StatisticsResponse,
    summary="Базовая статистика по PR и ревьюверам",
)
async def stats(
    session: Annotated[AsyncSession, Depends(get_session)],
) -> StatisticsResponse:
    total_prs = await session.scalar(select(func.count()).select_from(PullRequestModel))
    open_prs = await session.scalar(
        select(func.count()).select_from(PullRequestModel).where(PullRequestModel.status == Status.OPEN),
    )
    merged_prs = await session.scalar(
        select(func.count()).select_from(PullRequestModel).where(PullRequestModel.status == Status.MERGED),
    )

    prs = await session.scalars(select(PullRequestModel.reviewers))
    assignments: dict[str, int] = defaultdict(int)
    for reviewers in prs:
        for user_id in reviewers or []:
            assignments[user_id] += 1

    return StatisticsResponse(
        stats=Statistics(
            total_prs=total_prs or 0,
            open_prs=open_prs or 0,
            merged_prs=merged_prs or 0,
            assignments_per_user=assignments,
        )
    )
