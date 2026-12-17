
from sqlalchemy import (
    CheckConstraint,
    ForeignKey,
    Integer,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class WeeklyOff(Base):
    __tablename__ = "weekly_offs"

    __table_args__ = (
        UniqueConstraint(
            "employee_id",
            "day_of_week",
            name="uq_employee_weekly_off",
        ),
        CheckConstraint(
            "day_of_week >= 0 AND day_of_week <= 6",
            name="check_weekly_off_day",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    employee_id: Mapped[int] = mapped_column(
        ForeignKey("employees.id"),
        nullable=False,
        index=True,
    )

    # Monday = 0, Sunday = 6
    day_of_week: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    employee: Mapped["Employee"] = relationship(
        back_populates="weekly_offs",
    )
