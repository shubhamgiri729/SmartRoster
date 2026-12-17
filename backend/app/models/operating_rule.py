from datetime import date

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Date,
    ForeignKey,
    JSON,
    Integer,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class OperatingRule(Base):
    __tablename__ = "operating_rules"

    __table_args__ = (
        CheckConstraint(
            "minimum_staff >= 1",
            name="check_minimum_staff",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    process_id: Mapped[int] = mapped_column(
        ForeignKey("processes.id"),
        nullable=False,
        index=True,
    )

    # Monday = 0, Tuesday = 1, ..., Sunday = 6
    # Example: [0, 1, 2, 3, 4, 5, 6] means all seven days
    operating_days: Mapped[list[int]] = mapped_column(
        JSON,
        nullable=False,
        default=list,
    )

    # Whether this process remains closed on public holidays
    exclude_public_holidays: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
    )

    # Default minimum number of employees required
    minimum_staff: Mapped[int] = mapped_column(
        Integer,
        default=1,
        nullable=False,
    )

    # Optional weekday-specific minimum staffing.
    # Example: {"5": 2, "6": 2} means 2 employees on Saturday and Sunday.
    minimum_staff_by_weekday: Mapped[dict[str, int]] = mapped_column(
        JSON,
        default=dict,
        nullable=False,
    )

    effective_from: Mapped[date] = mapped_column(
        Date,
        nullable=False,
    )

    effective_until: Mapped[date | None] = mapped_column(
        Date,
        nullable=True,
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
    )

    process: Mapped["Process"] = relationship(
        back_populates="operating_rules",
    )
