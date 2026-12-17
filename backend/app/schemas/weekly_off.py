from pydantic import BaseModel, ConfigDict, Field, field_validator


class WeeklyOffCreate(BaseModel):
    employee_id: int = Field(gt=0)
    day_of_week: int = Field(ge=0, le=6)

    @field_validator("day_of_week")
    @classmethod
    def validate_day(cls, value):
        if value < 0 or value > 6:
            raise ValueError("Day must be between 0 and 6.")
        return value


class WeeklyOffResponse(BaseModel):
    id: int
    employee_id: int
    day_of_week: int

    model_config = ConfigDict(from_attributes=True)
