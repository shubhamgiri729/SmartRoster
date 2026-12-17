
from typing import Any, Optional
from datetime import date, time

from pydantic import BaseModel, ConfigDict


class RosterResponse(BaseModel):
    id: int
    year: int
    month: int
    status: str

    model_config = ConfigDict(from_attributes=True)


class RosterEntryResponse(BaseModel):
    id: int
    roster_id: int
    employee_id: int
    process_id: Optional[int] = None
    work_date: date
    status: str
    shift_start: Optional[time] = None
    shift_end: Optional[time] = None
    notes: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class RosterDetailResponse(BaseModel):
    roster: RosterResponse
    total_entries: int
    working_entries: int
    non_working_entries: int
    employee_count: int


class EmployeeRosterResponse(BaseModel):
    employee_id: int
    roster_id: int
    year: int
    month: int
    total_days: int
    working_days: int
    non_working_days: int
    entries: list[RosterEntryResponse]


class RosterGenerationResponse(BaseModel):
    message: str
    roster_id: int
    year: int
    month: int
    status: str
    entries_created: int
    summary: dict[str, Any]
    conflicts: list[dict[str, Any]]
    validation: Optional[dict[str, Any]] = None


class RosterEntryUpdate(BaseModel):
    process_id: Optional[int] = None
    status: Optional[str] = None
    shift_start: Optional[time] = None
    shift_end: Optional[time] = None
    notes: Optional[str] = None

    model_config = ConfigDict(extra="forbid")
