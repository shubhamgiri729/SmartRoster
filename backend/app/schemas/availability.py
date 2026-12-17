from datetime import date
from typing import Optional, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


AvailabilityType = Literal["planned_leave", "comp_off", "unavailable"]
AvailabilityStatus = Literal["pending", "approved", "rejected"]


class AvailabilityCreate(BaseModel):
    employee_id: int = Field(gt=0)
    availability_type: AvailabilityType
    start_date: date
    end_date: date
    reason: Optional[str] = Field(default=None, max_length=500)

    @model_validator(mode="after")
    def validate_dates(self):
        if self.end_date < self.start_date:
            raise ValueError("End date cannot be before start date.")
        return self


class AvailabilityUpdate(BaseModel):
    availability_type: Optional[AvailabilityType] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    reason: Optional[str] = Field(default=None, max_length=500)

    @model_validator(mode="after")
    def validate_dates(self):
        if self.start_date is not None and self.end_date is not None:
            if self.end_date < self.start_date:
                raise ValueError("End date cannot be before start date.")
        return self


class AvailabilityStatusUpdate(BaseModel):
    status: AvailabilityStatus


class AvailabilityResponse(BaseModel):
    id: int
    employee_id: int
    availability_type: str
    start_date: date
    end_date: date
    status: str
    reason: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)
