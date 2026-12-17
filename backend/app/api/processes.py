from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database import get_db
from app.models.process import Process
from app.models.brand import Brand
from app.schemas.process import (
    ProcessCreate,
    ProcessUpdate,
    ProcessResponse,
)


router = APIRouter(
    prefix="/api/processes",
    tags=["Process Management"]
)


# Create a process under a brand
@router.post(
    "/",
    response_model=ProcessResponse,
    status_code=status.HTTP_201_CREATED
)
def create_process(
    process_data: ProcessCreate,
    db: Session = Depends(get_db)
):
    brand = db.query(Brand).filter(
        Brand.id == process_data.brand_id
    ).first()

    if brand is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Selected brand does not exist."
        )

    if not brand.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot create a process under an inactive brand."
        )

    new_process = Process(**process_data.model_dump())

    db.add(new_process)

    try:
        db.commit()
        db.refresh(new_process)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A process with this code already exists under this brand."
        )

    return new_process


# Get all processes, with optional filters
@router.get("/", response_model=list[ProcessResponse])
def get_all_processes(
    brand_id: Optional[int] = None,
    q: Optional[str] = Query(
        default=None,
        description="Search process name or code"
    ),
    is_active: Optional[bool] = None,
    db: Session = Depends(get_db)
):
    query = db.query(Process)

    if brand_id is not None:
        brand = db.query(Brand).filter(
            Brand.id == brand_id
        ).first()

        if brand is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Brand not found."
            )

        query = query.filter(Process.brand_id == brand_id)

    if q:
        search_term = f"%{q.strip()}%"
        query = query.filter(
            (Process.name.ilike(search_term)) |
            (Process.code.ilike(search_term))
        )

    if is_active is not None:
        query = query.filter(Process.is_active == is_active)

    return query.order_by(Process.id).all()


# Get one process by ID
@router.get("/{process_id}", response_model=ProcessResponse)
def get_process(
    process_id: int,
    db: Session = Depends(get_db)
):
    process = db.query(Process).filter(
        Process.id == process_id
    ).first()

    if process is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Process not found."
        )

    return process


# Update process details
@router.patch("/{process_id}", response_model=ProcessResponse)
def update_process(
    process_id: int,
    process_data: ProcessUpdate,
    db: Session = Depends(get_db)
):
    process = db.query(Process).filter(
        Process.id == process_id
    ).first()

    if process is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Process not found."
        )

    update_data = process_data.model_dump(exclude_unset=True)

    for field in ("brand_id", "name", "code"):
        if field in update_data and update_data[field] is None:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"{field} cannot be empty."
            )

    # Validate the new brand if the process is being reassigned
    if "brand_id" in update_data:
        brand = db.query(Brand).filter(
            Brand.id == update_data["brand_id"]
        ).first()

        if brand is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Selected brand does not exist."
            )

        if not brand.is_active:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot assign a process to an inactive brand."
            )

    for field, value in update_data.items():
        setattr(process, field, value)

    try:
        db.commit()
        db.refresh(process)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A process with this code already exists under this brand."
        )

    return process


# Activate or deactivate a process
@router.patch("/{process_id}/status", response_model=ProcessResponse)
def update_process_status(
    process_id: int,
    is_active: bool,
    db: Session = Depends(get_db)
):
    process = db.query(Process).filter(
        Process.id == process_id
    ).first()

    if process is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Process not found."
        )

    process.is_active = is_active

    db.commit()
    db.refresh(process)

    return process
