from datetime import date
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, model_validator


class AssignmentCreate(BaseModel):
    employee_id: int = Field(gt=0)
    process_id: int = Field(gt=0)
    assigned_from: date
    assigned_until: Optional[date] = None

    @model_validator(mode="after")
    def validate_assignment_dates(self):
        if (
            self.assigned_until is not None
            and self.assigned_until < self.assigned_from
        ):
            raise ValueError(
                "Assignment end date cannot be before start date."
            )
        return self


class AssignmentUpdate(BaseModel):
    assigned_from: Optional[date] = None
    assigned_until: Optional[date] = None
    is_active: Optional[bool] = None

    @model_validator(mode="after")
    def validate_assignment_dates(self):
        if (
            self.assigned_from is not None
            and self.assigned_until is not None
            and self.assigned_until < self.assigned_from
        ):
            raise ValueError(
                "Assignment end date cannot be before start date."
            )
        return self


class AssignmentResponse(BaseModel):
    id: int
    employee_id: int
    process_id: int
    assigned_from: date
    assigned_until: Optional[date]
    is_active: bool

    model_config = ConfigDict(from_attributes=True)
