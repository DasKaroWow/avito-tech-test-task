from pydantic import BaseModel


class SetIsActiveRequest(BaseModel):
    user_id: str
    is_active: bool


class MassDeactivateRequest(BaseModel):
    team_name: str
    user_ids: list[str]


# ===========================================================


class User(BaseModel):
    user_id: str
    username: str
    team_name: str
    is_active: bool


# ===========================================================


class UserResponse(BaseModel):
    user: User


class MassDeactivateResponse(BaseModel):
    affected_prs: list[str]
