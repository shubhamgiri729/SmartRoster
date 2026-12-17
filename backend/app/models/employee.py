from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Employee(Base):
    __tablename__ = "employees"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    employee_code: Mapped[str] = mapped_column(
        String(30),
        unique=True,
        nullable=False,
        index=True,
    )

    first_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    last_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    email: Mapped[str] = mapped_column(
        String(150),
        unique=True,
        nullable=False,
    )

    phone: Mapped[str | None] = mapped_column(
        String(20),
        nullable=True,
    )

    # Every employee belongs to one pod
    pod_id: Mapped[int] = mapped_column(
        ForeignKey("pods.id"),
        nullable=False,
        index=True,
    )

    is_pod_lead: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        nullable=False,
    )

    # Relationship back to the employee's pod
    pod: Mapped["Pod"] = relationship(
        back_populates="employees",
    )
    
    
    # An employee can be assigned to multiple processes
    assignments: Mapped[list["EmployeeAssignment"]] = relationship(
        back_populates="employee",
        cascade="all, delete-orphan",
    )
    
    
    # Employee's recurring weekly-off schedule
    weekly_offs: Mapped[list["WeeklyOff"]] = relationship(
        back_populates="employee",
        cascade="all, delete-orphan",
    )

    # Employee's leave and availability records
    availability_records: Mapped[list["Availability"]] = relationship(
        back_populates="employee",
        cascade="all, delete-orphan",
    )


