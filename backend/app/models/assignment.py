
from datetime import date

from sqlalchemy import Boolean, Date, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class EmployeeAssignment(Base):
    __tablename__ = "employee_assignments"

    __table_args__ = (
        UniqueConstraint(
            "employee_id",
            "process_id",
            name="uq_employee_process",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    employee_id: Mapped[int] = mapped_column(
        ForeignKey("employees.id"),
        nullable=False,
        index=True,
    )

    process_id: Mapped[int] = mapped_column(
        ForeignKey("processes.id"),
        nullable=False,
        index=True,
    )

    assigned_from: Mapped[date] = mapped_column(
        Date,
        nullable=False,
    )

    assigned_until: Mapped[date | None] = mapped_column(
        Date,
        nullable=True,
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
    )

    # Assignment belongs to one employee
    employee: Mapped["Employee"] = relationship(
        back_populates="assignments",
    )

    # Assignment belongs to one process
    process: Mapped["Process"] = relationship(
        back_populates="assignments",
    )
