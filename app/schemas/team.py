from pydantic import BaseModel, Field


class TeamMember(BaseModel):
    user_id: str = Field(..., examples=["u1"])
    username: str = Field(..., examples=["Alicia"])
    is_active: bool = Field(..., examples=[True])


class Team(BaseModel):
    team_name: str = Field(..., examples=["backend"])
    members: list[TeamMember]


# ===========================================================


class TeamResponse(BaseModel):
    team: Team
