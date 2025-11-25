# pyright: reportImportCycles=none
from typing import TYPE_CHECKING

from app.schemas.pull_request import Status

if TYPE_CHECKING:
    from app.models.user import User

from datetime import datetime

from sqlalchemy import JSON, DateTime, Enum, ForeignKey, String, func
from sqlalchemy.ext.mutable import MutableList
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class PullRequest(Base):
    __tablename__ = "pull_requests"

    id: Mapped[str] = mapped_column(String(128), primary_key=True)
    name: Mapped[str] = mapped_column(String(128), nullable=False)
    author_id: Mapped[str] = mapped_column(String(128), ForeignKey("users.id", ondelete="RESTRICT"), nullable=False)
    status: Mapped[Status] = mapped_column(Enum(Status), default=Status.OPEN, nullable=False)
    reviewers: Mapped[list[str]] = mapped_column(MutableList.as_mutable(JSON), default=list, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    merged_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)

    author: Mapped[User] = relationship(back_populates="authored_pull_requests", lazy="selectin")
