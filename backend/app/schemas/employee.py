from typing import Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class EmployeeCreate(BaseModel):
    employee_code: str = Field(min_length=2, max_length=30)
    first_name: str = Field(min_length=2, max_length=100)
    last_name: str = Field(min_length=1, max_length=100)
    email: EmailStr
    phone: Optional[str] = Field(default=None, max_length=20)
    pod_id: int
    is_pod_lead: bool = False


class EmployeeUpdate(BaseModel):
    employee_code: Optional[str] = Field(
        default=None, min_length=2, max_length=30
    )
    first_name: Optional[str] = Field(
        default=None, min_length=2, max_length=100
    )
    last_name: Optional[str] = Field(
        default=None, min_length=1, max_length=100
    )
    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(default=None, max_length=20)
    pod_id: Optional[int] = None
    is_pod_lead: Optional[bool] = None
    is_active: Optional[bool] = None


class EmployeeResponse(BaseModel):
    id: int
    employee_code: str
    first_name: str
    last_name: str
    email: str
    phone: Optional[str]
    pod_id: int
    is_pod_lead: bool
    is_active: bool

    model_config = ConfigDict(from_attributes=True)
