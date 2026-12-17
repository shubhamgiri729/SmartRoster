from datetime import date
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, model_validator


class HolidayCreate(BaseModel):
    name: str = Field(min_length=2, max_length=150)
    holiday_date: date
    description: Optional[str] = Field(default=None, max_length=500)


class HolidayUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=2, max_length=150)
    holiday_date: Optional[date] = None
    description: Optional[str] = Field(default=None, max_length=500)
    is_active: Optional[bool] = None


class HolidayResponse(BaseModel):
    id: int
    name: str
    holiday_date: date
    description: Optional[str] = None
    is_active: bool

    model_config = ConfigDict(from_attributes=True)
