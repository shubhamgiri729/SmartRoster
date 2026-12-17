from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database import get_db
from app.models.employee import Employee
from app.models.pod import Pod
from app.schemas.employee import (
    EmployeeCreate,
    EmployeeUpdate,
    EmployeeResponse,
)


router = APIRouter(
    prefix="/api/employees",
    tags=["Employee Management"]
)


# Create a new employee
@router.post(
    "/",
    response_model=EmployeeResponse,
    status_code=status.HTTP_201_CREATED
)
def create_employee(
    employee_data: EmployeeCreate,
    db: Session = Depends(get_db)
):
    # Check whether the selected pod exists
    pod = db.query(Pod).filter(
        Pod.id == employee_data.pod_id
    ).first()

    if pod is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Selected pod does not exist."
        )

    new_employee = Employee(**employee_data.model_dump())

    db.add(new_employee)

    try:
        db.commit()
        db.refresh(new_employee)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Employee code or email already exists."
        )

    return new_employee


# Get all employees, with optional filters
@router.get("/", response_model=list[EmployeeResponse])
def get_all_employees(
    pod_id: Optional[int] = None,
    q: Optional[str] = Query(default=None, description="Search name, email or employee code"),
    is_active: Optional[bool] = None,
    db: Session = Depends(get_db)
):
    query = db.query(Employee)

    if pod_id is not None:
        pod = db.query(Pod).filter(Pod.id == pod_id).first()

        if pod is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Pod not found."
            )

        query = query.filter(Employee.pod_id == pod_id)

    if q:
        search_term = f"%{q.strip()}%"
        query = query.filter(
            (Employee.first_name.ilike(search_term)) |
            (Employee.last_name.ilike(search_term)) |
            (Employee.email.ilike(search_term)) |
            (Employee.employee_code.ilike(search_term))
        )

    if is_active is not None:
        query = query.filter(Employee.is_active == is_active)

    return query.order_by(Employee.id).all()


# Get an employee by ID
@router.get("/{employee_id}", response_model=EmployeeResponse)
def get_employee(
    employee_id: int,
    db: Session = Depends(get_db)
):
    employee = db.query(Employee).filter(
        Employee.id == employee_id
    ).first()

    if employee is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Employee not found."
        )

    return employee


# Update employee details
@router.patch("/{employee_id}", response_model=EmployeeResponse)
def update_employee(
    employee_id: int,
    employee_data: EmployeeUpdate,
    db: Session = Depends(get_db)
):
    employee = db.query(Employee).filter(
        Employee.id == employee_id
    ).first()

    if employee is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Employee not found."
        )

    update_data = employee_data.model_dump(exclude_unset=True)

    # Do not allow removing the employee's required pod
    if "pod_id" in update_data:
        if update_data["pod_id"] is None:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="An employee must belong to a pod."
            )

        pod = db.query(Pod).filter(
            Pod.id == update_data["pod_id"]
        ).first()

        if pod is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Selected pod does not exist."
            )

    # Do not allow required fields to be set to null
    required_fields = {
        "employee_code",
        "first_name",
        "last_name",
        "email",
    }

    for field in required_fields:
        if field in update_data and update_data[field] is None:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"{field} cannot be empty."
            )

    for field, value in update_data.items():
        setattr(employee, field, value)

    try:
        db.commit()
        db.refresh(employee)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Employee code or email already exists."
        )

    return employee


# Activate or deactivate an employee
@router.patch("/{employee_id}/status", response_model=EmployeeResponse)
def update_employee_status(
    employee_id: int,
    is_active: bool,
    db: Session = Depends(get_db)
):
    employee = db.query(Employee).filter(
        Employee.id == employee_id
    ).first()

    if employee is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Employee not found."
        )

    employee.is_active = is_active

    db.commit()
    db.refresh(employee)

    return employee
