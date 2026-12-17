from datetime import date
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class OperatingRuleCreate(BaseModel):
    process_id: int = Field(gt=0)

    # Monday = 0, Tuesday = 1, ..., Sunday = 6
    operating_days: list[int] = Field(min_length=1, max_length=7)

    exclude_public_holidays: bool = True

    minimum_staff: int = Field(ge=1)

    # Example: {"0": 3, "1": 3, "6": 2}
    minimum_staff_by_weekday: Optional[dict[int, int]] = None

    effective_from: date
    effective_until: Optional[date] = None

    @field_validator("operating_days")
    @classmethod
    def validate_operating_days(cls, value):
        if any(day < 0 or day > 6 for day in value):
            raise ValueError("Operating days must be between 0 and 6.")

        if len(value) != len(set(value)):
            raise ValueError("Operating days cannot contain duplicates.")

        return sorted(value)

    @field_validator("minimum_staff_by_weekday")
    @classmethod
    def validate_weekday_staff(cls, value):
        if value is not None:
            for day, staff_count in value.items():
                if day < 0 or day > 6:
                    raise ValueError("Weekday keys must be between 0 and 6.")

                if staff_count < 1:
                    raise ValueError("Minimum staffing must be at least 1.")

        return value

    @model_validator(mode="after")
    def validate_effective_dates(self):
        if (
            self.effective_until is not None
            and self.effective_until < self.effective_from
        ):
            raise ValueError(
                "Effective end date cannot be before start date."
            )

        if self.minimum_staff_by_weekday:
            non_operating_days = (
                set(self.minimum_staff_by_weekday.keys())
                - set(self.operating_days)
            )

            if non_operating_days:
                raise ValueError(
                    "Weekday staffing can only be set for operating days."
                )

        return self


class OperatingRuleUpdate(BaseModel):
    operating_days: Optional[list[int]] = Field(
        default=None, min_length=1, max_length=7
    )
    exclude_public_holidays: Optional[bool] = None
    minimum_staff: Optional[int] = Field(default=None, ge=1)
    minimum_staff_by_weekday: Optional[dict[int, int]] = None
    effective_from: Optional[date] = None
    effective_until: Optional[date] = None
    is_active: Optional[bool] = None


class OperatingRuleResponse(BaseModel):
    id: int
    process_id: int
    operating_days: list[int]
    exclude_public_holidays: bool
    minimum_staff: int
    minimum_staff_by_weekday: Optional[dict]
    effective_from: date
    effective_until: Optional[date]
    is_active: bool

    model_config = ConfigDict(from_attributes=True)
