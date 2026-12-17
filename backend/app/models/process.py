from sqlalchemy import Boolean, ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Process(Base):
    __tablename__ = "processes"

    __table_args__ = (
        UniqueConstraint(
            "brand_id",
            "code",
            name="uq_process_brand_code",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    brand_id: Mapped[int] = mapped_column(
        ForeignKey("brands.id"),
        nullable=False,
        index=True,
    )

    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    code: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
    )

    # Each process belongs to one brand
    brand: Mapped["Brand"] = relationship(
        back_populates="processes",
    )

    # A process can have multiple employee assignments
    assignments: Mapped[list["EmployeeAssignment"]] = relationship(
        back_populates="process",
        cascade="all, delete-orphan",
    )
    
    
    # Operating rules configured for this process
    operating_rules: Mapped[list["OperatingRule"]] = relationship(
        back_populates="process",
        cascade="all, delete-orphan",
    )

