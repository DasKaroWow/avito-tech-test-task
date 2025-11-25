import random

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import PullRequest as PullRequestModel
from app.models import User as UserModel
from app.schemas.pull_request import PullRequest, PullRequestCreateRequest, PullRequestResponse, Status
from app.schemas.user import MassDeactivateRequest


async def choose_reviewers(session: AsyncSession, author: UserModel) -> tuple[UserModel | None, UserModel | None]:
    available_users = list(
        await session.scalars(
            select(UserModel).where(
                UserModel.team_name == author.team_name,
                UserModel.is_active,
                UserModel.id != author.id,
            )
        )
    )

    if len(available_users) >= 2:
        return available_users[0], available_users[1]
    if len(available_users) == 1:
        return available_users[0], None
    return None, None


async def create_pr_entity(
    session: AsyncSession,
    author: UserModel,
    payload: PullRequestCreateRequest,
) -> PullRequestModel:
    pull_request = PullRequestModel(
        id=payload.pull_request_id,
        name=payload.pull_request_name,
        author_id=payload.author_id,
        reviewers=[],
    )

    reviewers = await choose_reviewers(session, author)
    if reviewers[0]:
        pull_request.reviewers.append(reviewers[0].id)
    if reviewers[1]:
        pull_request.reviewers.append(reviewers[1].id)

    session.add(pull_request)
    await session.commit()
    await session.refresh(pull_request)

    return pull_request


def pr_to_schema(pr: PullRequestModel) -> PullRequestResponse:
    return PullRequestResponse(
        pr=PullRequest(
            pull_request_id=pr.id,
            pull_request_name=pr.name,
            author_id=pr.author_id,
            status=pr.status,
            assigned_reviewers=pr.reviewers,
            created_at=pr.created_at,
            merged_at=pr.merged_at,
        )
    )


async def random_replace(
    session: AsyncSession, replaced_user: UserModel, current_reviewers: list[str]
) -> UserModel | None:
    exclude_ids = set(current_reviewers) | {replaced_user.id}

    available_users = list(
        await session.scalars(
            select(UserModel).where(
                UserModel.is_active,
                UserModel.id != replaced_user.id,
                UserModel.team_name == replaced_user.team_name,
                UserModel.id.not_in(exclude_ids),
            )
        )
    )
    if not available_users:
        return None

    return random.choice(available_users)  # noqa: S311


async def mass_deactivate_and_reassign(session: AsyncSession, payload: MassDeactivateRequest) -> list[str]:
    if not payload.user_ids:
        return []

    user_ids_set = set(payload.user_ids)

    users_to_deactivate = list(
        await session.scalars(
            select(UserModel).where(
                UserModel.team_name == payload.team_name,
                UserModel.id.in_(user_ids_set),
                UserModel.is_active,
            )
        )
    )

    if not users_to_deactivate:
        return []

    affected_prs = list(
        await session.scalars(
            select(PullRequestModel).where(
                PullRequestModel.author.has(team_name=payload.team_name),
                PullRequestModel.status == Status.OPEN,
                PullRequestModel.reviewers.overlap(payload.user_ids),
            )
        )
    )

    for pr in affected_prs:
        for old_user_id in list(pr.reviewers):
            if old_user_id not in user_ids_set:
                continue

            old_user = await session.get(UserModel, old_user_id)
            if old_user is None:
                pr.reviewers.remove(old_user_id)
                continue

            old_user.is_active = False

            new_user = await random_replace(session, old_user, pr.reviewers)

            pr.reviewers.remove(old_user_id)

            if new_user is not None:
                pr.reviewers.append(new_user.id)

    await session.commit()
    return [pr.id for pr in affected_prs]
