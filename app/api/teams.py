from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session
from app.models.team import Team as TeamModel
from app.models.user import User as UserModel
from app.schemas.exception import AppError, Error, ErrorCode, ErrorResponse
from app.schemas.team import Team, TeamMember, TeamResponse

router = APIRouter(prefix="/team", tags=["Teams"])
TEAM_EXISTS_ERROR = ErrorResponse(error=Error(code=ErrorCode.TEAM_EXISTS, message="team_name already exists"))
TEAM_NOT_FOUND_ERROR = ErrorResponse(error=Error(code=ErrorCode.NOT_FOUND, message="team_name not found"))


@router.post(
    "/add",
    status_code=status.HTTP_201_CREATED,
    response_model=TeamResponse,
    summary="Создать команду с участниками (создаёт/обновляет пользователей)",
    responses={
        400: {
            "model": ErrorResponse,
            "description": "Team already exists",
            "content": {"application/json": {"example": TEAM_EXISTS_ERROR.model_dump()}},
        }
    },
)
async def add(payload: Team, session: Annotated[AsyncSession, Depends(get_session)]) -> TeamResponse:
    existing_team = await session.get(TeamModel, payload.team_name)
    if existing_team is not None:
        raise AppError(status_code=status.HTTP_400_BAD_REQUEST, error=TEAM_EXISTS_ERROR)

    team = TeamModel(name=payload.team_name)
    session.add(team)

    for member in payload.members:
        db_user = await session.get(UserModel, member.user_id)

        if db_user is None:
            db_user = UserModel(
                id=member.user_id, username=member.username, is_active=member.is_active, team_name=payload.team_name
            )
            session.add(db_user)
        else:
            db_user.username = member.username
            db_user.is_active = member.is_active
            db_user.team_name = payload.team_name

    await session.commit()

    await session.refresh(team)
    users = team.members

    response_team = Team(
        team_name=payload.team_name,
        members=[TeamMember(user_id=user.id, username=user.username, is_active=user.is_active) for user in users],
    )

    return TeamResponse(team=response_team)


@router.get(
    "/get",
    status_code=status.HTTP_200_OK,
    response_model=Team,
    summary="Получить команду с участниками",
    responses={
        404: {
            "model": ErrorResponse,
            "description": "Team not found",
            "content": {"application/json": {"example": TEAM_NOT_FOUND_ERROR.model_dump()}},
        }
    },
)
async def get(
    team_name: str,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> Team:
    team = await session.get(TeamModel, team_name)
    if team is None:
        raise AppError(TEAM_NOT_FOUND_ERROR, status.HTTP_404_NOT_FOUND)

    users = team.members

    return Team(
        team_name=team_name,
        members=[
            TeamMember(
                user_id=user.id,
                username=user.username,
                is_active=user.is_active,
            )
            for user in users
        ],
    )
