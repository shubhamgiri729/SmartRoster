from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class BrandCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    code: str = Field(min_length=2, max_length=20)
    description: Optional[str] = None


class BrandUpdate(BaseModel):
    name: Optional[str] = Field(
        default=None, min_length=2, max_length=100
    )
    code: Optional[str] = Field(
        default=None, min_length=2, max_length=20
    )
    description: Optional[str] = None
    is_active: Optional[bool] = None


class BrandResponse(BaseModel):
    id: int
    name: str
    code: str
    description: Optional[str]
    is_active: bool

    model_config = ConfigDict(from_attributes=True)
