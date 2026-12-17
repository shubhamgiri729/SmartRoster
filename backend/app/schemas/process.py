from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class ProcessCreate(BaseModel):
    brand_id: int
    name: str = Field(min_length=2, max_length=100)
    code: str = Field(min_length=2, max_length=20)
    description: Optional[str] = None


class ProcessUpdate(BaseModel):
    brand_id: Optional[int] = None
    name: Optional[str] = Field(
        default=None, min_length=2, max_length=100
    )
    code: Optional[str] = Field(
        default=None, min_length=2, max_length=20
    )
    description: Optional[str] = None
    is_active: Optional[bool] = None


class ProcessResponse(BaseModel):
    id: int
    brand_id: int
    name: str
    code: str
    description: Optional[str]
    is_active: bool

    model_config = ConfigDict(from_attributes=True)
