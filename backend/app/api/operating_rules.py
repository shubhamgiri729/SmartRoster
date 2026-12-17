from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database import get_db
from app.models.operating_rule import OperatingRule
from app.models.process import Process
from app.schemas.operating_rule import (
    OperatingRuleCreate,
    OperatingRuleUpdate,
    OperatingRuleResponse,
)


router = APIRouter(
    prefix="/api/operating-rules",
    tags=["Operating Rules"]
)


def validate_process(db: Session, process_id: int):
    process = db.query(Process).filter(
        Process.id == process_id
    ).first()

    if process is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Process not found."
        )

    if not process.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot configure an inactive process."
        )

    return process


# Create an operating rule
@router.post(
    "/",
    response_model=OperatingRuleResponse,
    status_code=status.HTTP_201_CREATED
)
def create_operating_rule(
    rule_data: OperatingRuleCreate,
    db: Session = Depends(get_db)
):
    validate_process(db, rule_data.process_id)

    new_rule = OperatingRule(**rule_data.model_dump())

    db.add(new_rule)

    try:
        db.commit()
        db.refresh(new_rule)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Unable to create the operating rule."
        )

    return new_rule


# List rules, optionally filtered by process
@router.get("/", response_model=list[OperatingRuleResponse])
def get_operating_rules(
    process_id: Optional[int] = None,
    is_active: Optional[bool] = None,
    db: Session = Depends(get_db)
):
    query = db.query(OperatingRule)

    if process_id is not None:
        query = query.filter(
            OperatingRule.process_id == process_id
        )

    if is_active is not None:
        query = query.filter(
            OperatingRule.is_active == is_active
        )

    return query.order_by(OperatingRule.id).all()


# Get one operating rule
@router.get("/{rule_id}", response_model=OperatingRuleResponse)
def get_operating_rule(
    rule_id: int,
    db: Session = Depends(get_db)
):
    rule = db.query(OperatingRule).filter(
        OperatingRule.id == rule_id
    ).first()

    if rule is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Operating rule not found."
        )

    return rule


# Update an operating rule
@router.patch(
    "/{rule_id}",
    response_model=OperatingRuleResponse
)
def update_operating_rule(
    rule_id: int,
    rule_data: OperatingRuleUpdate,
    db: Session = Depends(get_db)
):
    rule = db.query(OperatingRule).filter(
        OperatingRule.id == rule_id
    ).first()

    if rule is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Operating rule not found."
        )

    update_data = rule_data.model_dump(exclude_unset=True)

    # Validate the final date range
    new_start = update_data.get(
        "effective_from", rule.effective_from
    )
    new_end = update_data.get(
        "effective_until", rule.effective_until
    )

    if new_end is not None and new_end < new_start:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Effective end date cannot be before start date."
        )

    # Validate operating weekdays
    new_days = update_data.get(
        "operating_days", rule.operating_days
    )

    if new_days is not None:
        if not new_days or any(day < 0 or day > 6 for day in new_days):
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Operating days must contain values from 0 to 6."
            )

        if len(new_days) != len(set(new_days)):
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Operating days cannot contain duplicates."
            )

        update_data["operating_days"] = sorted(new_days)

    new_default = update_data.get(
        "minimum_staff", rule.minimum_staff
    )

    if new_default is None or new_default < 1:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Minimum staffing must be at least 1."
        )

    new_staff_by_day = update_data.get(
        "minimum_staff_by_weekday",
        rule.minimum_staff_by_weekday
    )

    if new_staff_by_day is not None:
        for day, count in new_staff_by_day.items():
            if int(day) < 0 or int(day) > 6 or count < 1:
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail="Invalid weekday staffing configuration."
                )

        if not set(map(int, new_staff_by_day.keys())).issubset(
            set(new_days)
        ):
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Staffing can only be configured for operating days."
            )

    for field, value in update_data.items():
        setattr(rule, field, value)

    db.commit()
    db.refresh(rule)

    return rule
