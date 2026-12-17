from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database import get_db
from app.models.weekly_off import WeeklyOff
from app.models.employee import Employee
from app.schemas.weekly_off import (
    WeeklyOffCreate,
    WeeklyOffResponse,
)


router = APIRouter(
    prefix="/api/weekly-offs",
    tags=["Employee Weekly Offs"]
)


# Add a weekly off for an employee
@router.post(
    "/",
    response_model=WeeklyOffResponse,
    status_code=status.HTTP_201_CREATED
)
def create_weekly_off(
    off_data: WeeklyOffCreate,
    db: Session = Depends(get_db)
):
    employee = db.query(Employee).filter(
        Employee.id == off_data.employee_id
    ).first()

    if employee is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Employee not found."
        )

    if not employee.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot configure weekly offs for an inactive employee."
        )

    new_off = WeeklyOff(**off_data.model_dump())

    db.add(new_off)

    try:
        db.commit()
        db.refresh(new_off)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This employee already has a weekly off on that day."
        )

    return new_off


# Get weekly offs, optionally filtered by employee
@router.get("/", response_model=list[WeeklyOffResponse])
def get_weekly_offs(
    employee_id: int = None,
    db: Session = Depends(get_db)
):
    query = db.query(WeeklyOff)

    if employee_id is not None:
        query = query.filter(
            WeeklyOff.employee_id == employee_id
        )

    return query.order_by(
        WeeklyOff.employee_id,
        WeeklyOff.day_of_week
    ).all()


# Get one weekly-off record
@router.get("/{off_id}", response_model=WeeklyOffResponse)
def get_weekly_off(
    off_id: int,
    db: Session = Depends(get_db)
):
    off = db.query(WeeklyOff).filter(
        WeeklyOff.id == off_id
    ).first()

    if off is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Weekly-off record not found."
        )

    return off


# Remove a weekly-off record
@router.delete("/{off_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_weekly_off(
    off_id: int,
    db: Session = Depends(get_db)
):
    off = db.query(WeeklyOff).filter(
        WeeklyOff.id == off_id
    ).first()

    if off is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Weekly-off record not found."
        )

    db.delete(off)
    db.commit()

    return None
