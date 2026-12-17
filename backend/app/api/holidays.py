from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.holiday import Holiday
from app.schemas.holidays import (
    HolidayCreate,
    HolidayUpdate,
    HolidayResponse,
)

router = APIRouter(
    prefix="/api/holidays",
    tags=["Public Holidays"]
)


@router.post("/", response_model=HolidayResponse, status_code=201)
def create_holiday(
    data: HolidayCreate,
    db: Session = Depends(get_db)
):
    holiday = Holiday(
        name=data.name,
        holiday_date=data.holiday_date,
        description=data.description,
        is_active=True,
    )

    db.add(holiday)

    try:
        db.commit()
        db.refresh(holiday)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="A holiday already exists on this date."
        )

    return holiday


@router.get("/", response_model=list[HolidayResponse])
def get_holidays(
    from_date: Optional[date] = None,
    to_date: Optional[date] = None,
    is_active: Optional[bool] = None,
    db: Session = Depends(get_db)
):
    if from_date and to_date and to_date < from_date:
        raise HTTPException(
            status_code=422,
            detail="to_date cannot be before from_date."
        )

    query = db.query(Holiday)

    if from_date is not None:
        query = query.filter(Holiday.holiday_date >= from_date)

    if to_date is not None:
        query = query.filter(Holiday.holiday_date <= to_date)

    if is_active is not None:
        query = query.filter(Holiday.is_active == is_active)

    return query.order_by(Holiday.holiday_date.asc()).all()


@router.get("/{holiday_id}", response_model=HolidayResponse)
def get_holiday(
    holiday_id: int,
    db: Session = Depends(get_db)
):
    holiday = db.query(Holiday).filter(
        Holiday.id == holiday_id
    ).first()

    if not holiday:
        raise HTTPException(
            status_code=404,
            detail="Holiday not found."
        )

    return holiday


@router.patch("/{holiday_id}", response_model=HolidayResponse)
def update_holiday(
    holiday_id: int,
    data: HolidayUpdate,
    db: Session = Depends(get_db)
):
    holiday = db.query(Holiday).filter(
        Holiday.id == holiday_id
    ).first()

    if not holiday:
        raise HTTPException(
            status_code=404,
            detail="Holiday not found."
        )

    updates = data.model_dump(exclude_unset=True)

    # Required database fields cannot be set to null.
    if "name" in updates and updates["name"] is None:
        raise HTTPException(
            status_code=422,
            detail="Holiday name cannot be null."
        )

    if "holiday_date" in updates and updates["holiday_date"] is None:
        raise HTTPException(
            status_code=422,
            detail="Holiday date cannot be null."
        )

    for field, value in updates.items():
        setattr(holiday, field, value)

    try:
        db.commit()
        db.refresh(holiday)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Another holiday already exists on this date."
        )

    return holiday


@router.patch(
    "/{holiday_id}/status",
    response_model=HolidayResponse
)
def update_holiday_status(
    holiday_id: int,
    is_active: bool,
    db: Session = Depends(get_db)
):
    holiday = db.query(Holiday).filter(
        Holiday.id == holiday_id
    ).first()

    if not holiday:
        raise HTTPException(
            status_code=404,
            detail="Holiday not found."
        )

    holiday.is_active = is_active

    db.commit()
    db.refresh(holiday)

    return holiday
