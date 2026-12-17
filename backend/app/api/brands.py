from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database import get_db
from app.models.brand import Brand
from app.schemas.brand import BrandCreate, BrandUpdate, BrandResponse


router = APIRouter(
    prefix="/api/brands",
    tags=["Brand Management"]
)


# Create a new brand
@router.post(
    "/",
    response_model=BrandResponse,
    status_code=status.HTTP_201_CREATED
)
def create_brand(
    brand_data: BrandCreate,
    db: Session = Depends(get_db)
):
    new_brand = Brand(**brand_data.model_dump())

    db.add(new_brand)

    try:
        db.commit()
        db.refresh(new_brand)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A brand with this name or code already exists."
        )

    return new_brand


# Get all brands with optional filters
@router.get("/", response_model=list[BrandResponse])
def get_all_brands(
    q: Optional[str] = Query(
        default=None,
        description="Search brand name or code"
    ),
    is_active: Optional[bool] = None,
    db: Session = Depends(get_db)
):
    query = db.query(Brand)

    if q:
        search_term = f"%{q.strip()}%"
        query = query.filter(
            (Brand.name.ilike(search_term)) |
            (Brand.code.ilike(search_term))
        )

    if is_active is not None:
        query = query.filter(Brand.is_active == is_active)

    return query.order_by(Brand.id).all()


# Get a brand by ID
@router.get("/{brand_id}", response_model=BrandResponse)
def get_brand(
    brand_id: int,
    db: Session = Depends(get_db)
):
    brand = db.query(Brand).filter(
        Brand.id == brand_id
    ).first()

    if brand is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Brand not found."
        )

    return brand


# Update brand details
@router.patch("/{brand_id}", response_model=BrandResponse)
def update_brand(
    brand_id: int,
    brand_data: BrandUpdate,
    db: Session = Depends(get_db)
):
    brand = db.query(Brand).filter(
        Brand.id == brand_id
    ).first()

    if brand is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Brand not found."
        )

    update_data = brand_data.model_dump(exclude_unset=True)

    for field in ("name", "code"):
        if field in update_data and update_data[field] is None:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"{field} cannot be empty."
            )

    for field, value in update_data.items():
        setattr(brand, field, value)

    try:
        db.commit()
        db.refresh(brand)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A brand with this name or code already exists."
        )

    return brand


# Activate or deactivate a brand
@router.patch("/{brand_id}/status", response_model=BrandResponse)
def update_brand_status(
    brand_id: int,
    is_active: bool,
    db: Session = Depends(get_db)
):
    brand = db.query(Brand).filter(
        Brand.id == brand_id
    ).first()

    if brand is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Brand not found."
        )

    brand.is_active = is_active

    db.commit()
    db.refresh(brand)

    return brand
