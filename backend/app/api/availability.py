from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.employee import Employee
from app.models.availability import Availability
from app.schemas.availability import (
    AvailabilityCreate,
    AvailabilityUpdate,
    AvailabilityStatusUpdate,
    AvailabilityResponse,
)

router = APIRouter(
    prefix="/api/availability",
    tags=["Employee Availability"]
)


@router.post("/", response_model=AvailabilityResponse, status_code=201)
def create_availability(
    data: AvailabilityCreate,
    db: Session = Depends(get_db)
):
    employee = db.query(Employee).filter(
        Employee.id == data.employee_id
    ).first()

    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found.")

    if not employee.is_active:
        raise HTTPException(
            status_code=400,
            detail="Cannot create availability for an inactive employee."
        )

    record = Availability(
        employee_id=data.employee_id,
        availability_type=data.availability_type,
        start_date=data.start_date,
        end_date=data.end_date,
        status="pending",
        reason=data.reason,
    )

    db.add(record)
    db.commit()
    db.refresh(record)

    return record


@router.get("/", response_model=list[AvailabilityResponse])
def get_availability(
    employee_id: Optional[int] = None,
    availability_type: Optional[str] = None,
    status: Optional[str] = None,
    from_date: Optional[date] = None,
    to_date: Optional[date] = None,
    db: Session = Depends(get_db)
):
    query = db.query(Availability)

    if employee_id is not None:
        query = query.filter(Availability.employee_id == employee_id)

    if availability_type is not None:
        query = query.filter(
            Availability.availability_type == availability_type
        )

    if status is not None:
        query = query.filter(Availability.status == status)

    # Return records that overlap the requested date range.
    if from_date is not None:
        query = query.filter(Availability.end_date >= from_date)

    if to_date is not None:
        query = query.filter(Availability.start_date <= to_date)

    return query.order_by(Availability.start_date.asc()).all()


@router.get("/{availability_id}", response_model=AvailabilityResponse)
def get_availability_by_id(
    availability_id: int,
    db: Session = Depends(get_db)
):
    record = db.query(Availability).filter(
        Availability.id == availability_id
    ).first()

    if not record:
        raise HTTPException(
            status_code=404,
            detail="Availability record not found."
        )

    return record


@router.patch("/{availability_id}", response_model=AvailabilityResponse)
def update_availability(
    availability_id: int,
    data: AvailabilityUpdate,
    db: Session = Depends(get_db)
):
    record = db.query(Availability).filter(
        Availability.id == availability_id
    ).first()

    if not record:
        raise HTTPException(
            status_code=404,
            detail="Availability record not found."
        )

    if record.status != "pending":
        raise HTTPException(
            status_code=400,
            detail="Only pending availability requests can be edited."
        )

    updates = data.model_dump(exclude_unset=True)

    final_start = updates.get("start_date", record.start_date)
    final_end = updates.get("end_date", record.end_date)

    if final_end < final_start:
        raise HTTPException(
            status_code=422,
            detail="End date cannot be before start date."
        )

    for field, value in updates.items():
        setattr(record, field, value)

    db.commit()
    db.refresh(record)

    return record


@router.patch(
    "/{availability_id}/status",
    response_model=AvailabilityResponse
)
def update_availability_status(
    availability_id: int,
    data: AvailabilityStatusUpdate,
    db: Session = Depends(get_db)
):
    record = db.query(Availability).filter(
        Availability.id == availability_id
    ).first()

    if not record:
        raise HTTPException(
            status_code=404,
            detail="Availability record not found."
        )

    if record.status != "pending":
        raise HTTPException(
            status_code=400,
            detail="Only pending requests can be approved or rejected."
        )

    record.status = data.status

    db.commit()
    db.refresh(record)

    return record
