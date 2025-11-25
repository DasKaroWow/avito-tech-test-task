from datetime import datetime
from enum import Enum

from pydantic import BaseModel


class Status(str, Enum):
    OPEN = "OPEN"
    MERGED = "MERGED"


# ===========================================================


class PullRequestCreateRequest(BaseModel):
    pull_request_id: str
    pull_request_name: str
    author_id: str


class PullRequestMergeRequest(BaseModel):
    pull_request_id: str


class PullRequestReassignRequest(BaseModel):
    pull_request_id: str
    old_user_id: str


# ===========================================================


class PullRequest(BaseModel):
    pull_request_id: str
    pull_request_name: str
    author_id: str
    status: Status
    assigned_reviewers: list[str]  # user_id назначенных ревьюверов (0..2)
    created_at: datetime | None = None
    merged_at: datetime | None = None


class PullRequestShort(BaseModel):
    pull_request_id: str
    pull_request_name: str
    author_id: str
    status: Status


# ===========================================================


class PullRequestResponse(BaseModel):
    pr: PullRequest


class PullRequestReassignResponse(PullRequestResponse):
    replaced_by: str


class PullRequestShortResponse(BaseModel):
    user_id: str
    pull_requests: list[PullRequestShort]
