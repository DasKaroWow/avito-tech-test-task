from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.models.pull_request import PullRequest

from sqlalchemy import Boolean, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(String(128), primary_key=True)
    username: Mapped[str] = mapped_column(String(128), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False)

    team_name: Mapped[str] = mapped_column(ForeignKey("teams.name", ondelete="CASCADE"), nullable=False)

    authored_pull_requests: Mapped[list[PullRequest]] = relationship(
        back_populates="author",
        cascade="all, delete-orphan",
    )
