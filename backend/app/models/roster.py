from datetime import datetime

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    Integer,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Roster(Base):
    __tablename__ = "rosters"

    __table_args__ = (
        UniqueConstraint(
            "year",
            "month",
            name="uq_roster_year_month",
        ),
        CheckConstraint(
            "month >= 1 AND month <= 12",
            name="check_roster_month",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    year: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    month: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    # draft, published, archived
    status: Mapped[str] = mapped_column(
        String(20),
        default="draft",
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        nullable=False,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False,
    )

    # One roster contains multiple daily entries
    entries: Mapped[list["RosterEntry"]] = relationship(
        back_populates="roster",
        cascade="all, delete-orphan",
    )
