from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database import get_db
from app.models.assignment import EmployeeAssignment
from app.models.employee import Employee
from app.models.process import Process
from app.models.brand import Brand

from app.schemas.assignment import (
    AssignmentCreate,
    AssignmentUpdate,
    AssignmentResponse,
)


router = APIRouter(
    prefix="/api/assignments",
    tags=["Employee-Process Assignments"]
)


# Create an employee-process assignment
@router.post(
    "/",
    response_model=AssignmentResponse,
    status_code=status.HTTP_201_CREATED
)
def create_assignment(
    assignment_data: AssignmentCreate,
    db: Session = Depends(get_db)
):
    employee = db.query(Employee).filter(
        Employee.id == assignment_data.employee_id
    ).first()

    if employee is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Employee not found."
        )

    if not employee.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot assign an inactive employee."
        )

    process = db.query(Process).filter(
        Process.id == assignment_data.process_id
    ).first()

    if process is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Process not found."
        )

    if not process.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot assign an employee to an inactive process."
        )

    brand = db.query(Brand).filter(
        Brand.id == process.brand_id
    ).first()

    if brand is None or not brand.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="The process belongs to an inactive or unavailable brand."
        )

    new_assignment = EmployeeAssignment(
        **assignment_data.model_dump()
    )

    db.add(new_assignment)

    try:
        db.commit()
        db.refresh(new_assignment)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=(
                "This employee is already registered for this process. "
                "Update the existing assignment instead."
            )
        )

    return new_assignment


# List assignments with optional filters
@router.get("/", response_model=list[AssignmentResponse])
def get_all_assignments(
    employee_id: Optional[int] = None,
    process_id: Optional[int] = None,
    brand_id: Optional[int] = None,
    is_active: Optional[bool] = None,
    db: Session = Depends(get_db)
):
    query = db.query(EmployeeAssignment)

    if employee_id is not None:
        query = query.filter(
            EmployeeAssignment.employee_id == employee_id
        )

    if process_id is not None:
        query = query.filter(
            EmployeeAssignment.process_id == process_id
        )

    if brand_id is not None:
        query = query.join(
            Process,
            EmployeeAssignment.process_id == Process.id
        ).filter(Process.brand_id == brand_id)

    if is_active is not None:
        query = query.filter(
            EmployeeAssignment.is_active == is_active
        )

    return query.order_by(EmployeeAssignment.id).all()


# Get one assignment
@router.get("/{assignment_id}", response_model=AssignmentResponse)
def get_assignment(
    assignment_id: int,
    db: Session = Depends(get_db)
):
    assignment = db.query(EmployeeAssignment).filter(
        EmployeeAssignment.id == assignment_id
    ).first()

    if assignment is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Assignment not found."
        )

    return assignment


# Update an assignment
@router.patch(
    "/{assignment_id}",
    response_model=AssignmentResponse
)
def update_assignment(
    assignment_id: int,
    assignment_data: AssignmentUpdate,
    db: Session = Depends(get_db)
):
    assignment = db.query(EmployeeAssignment).filter(
        EmployeeAssignment.id == assignment_id
    ).first()

    if assignment is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Assignment not found."
        )

    update_data = assignment_data.model_dump(exclude_unset=True)

    # Validate the final date range, including unchanged values
    new_start = update_data.get(
        "assigned_from", assignment.assigned_from
    )
    new_end = update_data.get(
        "assigned_until", assignment.assigned_until
    )

    if new_end is not None and new_end < new_start:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Assignment end date cannot be before start date."
        )

    for field, value in update_data.items():
        setattr(assignment, field, value)

    db.commit()
    db.refresh(assignment)

    return assignment


# Activate or deactivate an assignment
@router.patch(
    "/{assignment_id}/status",
    response_model=AssignmentResponse
)
def update_assignment_status(
    assignment_id: int,
    is_active: bool,
    db: Session = Depends(get_db)
):
    assignment = db.query(EmployeeAssignment).filter(
        EmployeeAssignment.id == assignment_id
    ).first()

    if assignment is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Assignment not found."
        )

    assignment.is_active = is_active

    db.commit()
    db.refresh(assignment)

    return assignment
