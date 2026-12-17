
from datetime import date, time

from sqlalchemy import (
    CheckConstraint,
    Date,
    ForeignKey,
    String,
    Text,
    Time,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class RosterEntry(Base):
    __tablename__ = "roster_entries"

    __table_args__ = (
        CheckConstraint(
            "status IN ('working', 'weekly_off', 'leave', "
            "'comp_off', 'holiday', 'unavailable')",
            name="check_roster_entry_status",
        ),
        CheckConstraint(
            "shift_end IS NULL OR shift_start IS NULL "
            "OR shift_end > shift_start",
            name="check_roster_shift_time",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    roster_id: Mapped[int] = mapped_column(
        ForeignKey("rosters.id"),
        nullable=False,
        index=True,
    )

    employee_id: Mapped[int] = mapped_column(
        ForeignKey("employees.id"),
        nullable=False,
        index=True,
    )

    # Nullable because a weekly off or leave does not belong
    # to a particular process.
    process_id: Mapped[int | None] = mapped_column(
        ForeignKey("processes.id"),
        nullable=True,
        index=True,
    )

    work_date: Mapped[date] = mapped_column(
        Date,
        nullable=False,
        index=True,
    )

    # working, weekly_off, leave, comp_off, holiday, unavailable
    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    shift_start: Mapped[time | None] = mapped_column(
        Time,
        nullable=True,
    )

    shift_end: Mapped[time | None] = mapped_column(
        Time,
        nullable=True,
    )

    notes: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    # Relationship with the monthly roster
    roster: Mapped["Roster"] = relationship(
        back_populates="entries",
    )

    # Employee assigned to this roster entry
    employee: Mapped["Employee"] = relationship()

    # Process associated with this entry, if applicable
    process: Mapped["Process | None"] = relationship()
