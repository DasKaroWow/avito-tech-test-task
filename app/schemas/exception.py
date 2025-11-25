from enum import Enum

from fastapi import HTTPException
from pydantic import BaseModel


class ErrorCode(str, Enum):
    TEAM_EXISTS = "TEAM_EXISTS"
    PR_EXISTS = "PR_EXISTS"
    PR_MERGED = "PR_MERGED"
    NOT_ASSIGNED = "NOT_ASSIGNED"
    NO_CANDIDATE = "NO_CANDIDATE"
    NOT_FOUND = "NOT_FOUND"
    VALIDATION_ERROR = "VALIDATION_ERROR"
    GENERIC_ERROR = "GENERIC_ERROR"


class Error(BaseModel):
    code: ErrorCode
    message: str


class ErrorResponse(BaseModel):
    error: Error


class AppError(HTTPException):
    def __init__(self, error: ErrorResponse, status_code: int = 400) -> None:
        self.error = error
        super().__init__(
            status_code=status_code,
            detail=error.model_dump(),
        )
