
from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db

from app.models.roster import Roster
from app.models.roster_entry import RosterEntry
from app.models.employee import Employee
from app.models.process import Process
from app.models.assignment import EmployeeAssignment

from app.schemas.roster import (
    RosterGenerationResponse,
    RosterResponse,
    RosterEntryResponse,
    RosterDetailResponse,
    EmployeeRosterResponse,
    RosterEntryUpdate,
)

from app.services.roster_generator import generate_monthly_entries
from app.services.roster_validator import validate_roster


router = APIRouter(
    prefix="/api/rosters",
    tags=["Roster Management"]
)


def create_roster_entries(roster_id: int, entries: list):
    """Convert generated entry dictionaries into database objects."""

    return [
        RosterEntry(
            roster_id=roster_id,
            employee_id=entry["employee_id"],
            process_id=entry["process_id"],
            work_date=entry["work_date"],
            status=entry["status"],
            shift_start=entry["shift_start"],
            shift_end=entry["shift_end"],
            notes=entry["notes"],
        )
        for entry in entries
    ]


# -------------------------------------------------
# 1. GENERATE A NEW MONTHLY ROSTER
# -------------------------------------------------

@router.post(
    "/generate",
    response_model=RosterGenerationResponse,
    status_code=201
)
def generate_roster(
    year: int,
    month: int,
    db: Session = Depends(get_db)
):
    if year < 2020 or year > 2100:
        raise HTTPException(
            status_code=422,
            detail="Year must be between 2020 and 2100."
        )

    if month < 1 or month > 12:
        raise HTTPException(
            status_code=422,
            detail="Month must be between 1 and 12."
        )

    existing_roster = db.query(Roster).filter(
        Roster.year == year,
        Roster.month == month
    ).first()

    if existing_roster:
        raise HTTPException(
            status_code=409,
            detail=(
                f"A roster already exists for {year}-{month:02d}. "
                "Use the regenerate endpoint for an existing draft."
            )
        )

    try:
        result = generate_monthly_entries(
            db=db,
            year=year,
            month=month
        )

        roster = Roster(
            year=year,
            month=month,
            status="draft"
        )

        db.add(roster)
        db.flush()

        roster_entries = create_roster_entries(
            roster.id,
            result["entries"]
        )

        db.add_all(roster_entries)
        db.flush()

        # Validate the newly generated roster before committing.
        validation_result = validate_roster(
            db=db,
            roster_id=roster.id
        )

        if validation_result is None:
            raise RuntimeError(
                "Unable to validate the generated roster."
            )

        db.commit()
        db.refresh(roster)

        return {
            "message": "Monthly roster generated successfully.",
            "roster_id": roster.id,
            "year": roster.year,
            "month": roster.month,
            "status": roster.status,
            "entries_created": len(roster_entries),
            "summary": result["summary"],
            "conflicts": result["conflicts"],
            "validation": validation_result
        }

    except HTTPException:
        db.rollback()
        raise

    except Exception as error:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail=f"Roster generation failed: {str(error)}"
        )


# -------------------------------------------------
# 2. REGENERATE AN EXISTING DRAFT ROSTER
# -------------------------------------------------

@router.post("/{roster_id}/regenerate")
def regenerate_roster(
    roster_id: int,
    db: Session = Depends(get_db)
):
    roster = db.query(Roster).filter(
        Roster.id == roster_id
    ).first()

    if not roster:
        raise HTTPException(
            status_code=404,
            detail="Roster not found."
        )

    if roster.status != "draft":
        raise HTTPException(
            status_code=409,
            detail=(
                "Only draft rosters can be regenerated. "
                "Published or archived rosters cannot be replaced."
            )
        )

    try:
        result = generate_monthly_entries(
            db=db,
            year=roster.year,
            month=roster.month
        )

        previous_entries_count = db.query(
            RosterEntry
        ).filter(
            RosterEntry.roster_id == roster_id
        ).count()

        db.query(RosterEntry).filter(
            RosterEntry.roster_id == roster_id
        ).delete(
            synchronize_session=False
        )

        roster_entries = create_roster_entries(
            roster.id,
            result["entries"]
        )

        db.add_all(roster_entries)
        db.flush()

        validation_result = validate_roster(
            db=db,
            roster_id=roster_id
        )

        if validation_result is None:
            raise RuntimeError(
                "Unable to validate the regenerated roster."
            )

        db.commit()
        db.refresh(roster)

        return {
            "message": "Draft roster regenerated successfully.",
            "roster_id": roster.id,
            "year": roster.year,
            "month": roster.month,
            "status": roster.status,
            "previous_entries_count": previous_entries_count,
            "entries_created": len(roster_entries),
            "summary": result["summary"],
            "generator_conflicts": result["conflicts"],
            "validation": validation_result
        }

    except HTTPException:
        db.rollback()
        raise

    except Exception as error:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail=f"Roster regeneration failed: {str(error)}"
        )


# -------------------------------------------------
# 3. GET ALL ROSTERS
# -------------------------------------------------

@router.get("/", response_model=list[RosterResponse])
def get_all_rosters(
    year: Optional[int] = None,
    month: Optional[int] = None,
    status: Optional[str] = None,
    db: Session = Depends(get_db)
):
    query = db.query(Roster)

    if year is not None:
        query = query.filter(Roster.year == year)

    if month is not None:
        if month < 1 or month > 12:
            raise HTTPException(
                status_code=422,
                detail="Month must be between 1 and 12."
            )

        query = query.filter(Roster.month == month)

    if status is not None:
        query = query.filter(Roster.status == status)

    return query.order_by(
        Roster.year.desc(),
        Roster.month.desc()
    ).all()


# -------------------------------------------------
# 4. GET ROSTER DETAILS AND SUMMARY
# -------------------------------------------------

@router.get(
    "/{roster_id}",
    response_model=RosterDetailResponse
)
def get_roster_details(
    roster_id: int,
    db: Session = Depends(get_db)
):
    roster = db.query(Roster).filter(
        Roster.id == roster_id
    ).first()

    if not roster:
        raise HTTPException(
            status_code=404,
            detail="Roster not found."
        )

    entries = db.query(RosterEntry).filter(
        RosterEntry.roster_id == roster_id
    ).all()

    working_entries = [
        entry for entry in entries
        if entry.status == "working"
    ]

    employee_count = len({
        entry.employee_id for entry in entries
    })

    return {
        "roster": roster,
        "total_entries": len(entries),
        "working_entries": len(working_entries),
        "non_working_entries": (
            len(entries) - len(working_entries)
        ),
        "employee_count": employee_count,
    }


# -------------------------------------------------
# 5. GET ROSTER ENTRIES WITH FILTERS
# -------------------------------------------------

@router.get(
    "/{roster_id}/entries",
    response_model=list[RosterEntryResponse]
)
def get_roster_entries(
    roster_id: int,
    employee_id: Optional[int] = None,
    process_id: Optional[int] = None,
    entry_status: Optional[str] = None,
    work_date: Optional[date] = None,
    db: Session = Depends(get_db)
):
    roster = db.query(Roster).filter(
        Roster.id == roster_id
    ).first()

    if not roster:
        raise HTTPException(
            status_code=404,
            detail="Roster not found."
        )

    query = db.query(RosterEntry).filter(
        RosterEntry.roster_id == roster_id
    )

    if employee_id is not None:
        query = query.filter(
            RosterEntry.employee_id == employee_id
        )

    if process_id is not None:
        query = query.filter(
            RosterEntry.process_id == process_id
        )

    if entry_status is not None:
        query = query.filter(
            RosterEntry.status == entry_status
        )

    if work_date is not None:
        query = query.filter(
            RosterEntry.work_date == work_date
        )

    return query.order_by(
        RosterEntry.work_date.asc(),
        RosterEntry.employee_id.asc()
    ).all()


# -------------------------------------------------
# 6. GET INDIVIDUAL EMPLOYEE MONTHLY SCHEDULE
# -------------------------------------------------

@router.get(
    "/{roster_id}/employees/{employee_id}",
    response_model=EmployeeRosterResponse
)
def get_employee_roster(
    roster_id: int,
    employee_id: int,
    db: Session = Depends(get_db)
):
    roster = db.query(Roster).filter(
        Roster.id == roster_id
    ).first()

    if not roster:
        raise HTTPException(
            status_code=404,
            detail="Roster not found."
        )

    employee = db.query(Employee).filter(
        Employee.id == employee_id
    ).first()

    if not employee:
        raise HTTPException(
            status_code=404,
            detail="Employee not found."
        )

    entries = db.query(RosterEntry).filter(
        RosterEntry.roster_id == roster_id,
        RosterEntry.employee_id == employee_id
    ).order_by(
        RosterEntry.work_date.asc()
    ).all()

    if not entries:
        raise HTTPException(
            status_code=404,
            detail="No roster entries found for this employee."
        )

    working_days = sum(
        1 for entry in entries
        if entry.status == "working"
    )

    return {
        "employee_id": employee_id,
        "roster_id": roster_id,
        "year": roster.year,
        "month": roster.month,
        "total_days": len(entries),
        "working_days": working_days,
        "non_working_days": len(entries) - working_days,
        "entries": entries,
    }


# -------------------------------------------------
# 7. VALIDATE SAVED ROSTER
# -------------------------------------------------

@router.get("/{roster_id}/validate")
def validate_saved_roster(
    roster_id: int,
    db: Session = Depends(get_db)
):
    roster = db.query(Roster).filter(
        Roster.id == roster_id
    ).first()

    if not roster:
        raise HTTPException(
            status_code=404,
            detail="Roster not found."
        )

    return validate_roster(
        db=db,
        roster_id=roster_id
    )


# -------------------------------------------------
# 8. MANUALLY UPDATE A ROSTER ENTRY
# -------------------------------------------------

@router.patch("/{roster_id}/entries/{entry_id}")
def update_roster_entry(
    roster_id: int,
    entry_id: int,
    payload: RosterEntryUpdate,
    db: Session = Depends(get_db)
):
    roster = db.query(Roster).filter(
        Roster.id == roster_id
    ).first()

    if not roster:
        raise HTTPException(
            status_code=404,
            detail="Roster not found."
        )

    if roster.status != "draft":
        raise HTTPException(
            status_code=409,
            detail="Only draft rosters can be manually edited."
        )

    entry = db.query(RosterEntry).filter(
        RosterEntry.id == entry_id,
        RosterEntry.roster_id == roster_id
    ).first()

    if not entry:
        raise HTTPException(
            status_code=404,
            detail="Roster entry not found."
        )

    update_data = payload.model_dump(
        exclude_unset=True
    )

    if not update_data:
        raise HTTPException(
            status_code=400,
            detail="Provide at least one field to update."
        )

    allowed_statuses = {
        "working",
        "weekly_off",
        "leave",
        "comp_off",
        "holiday",
        "unavailable"
    }

    if (
        "status" in update_data
        and update_data["status"] not in allowed_statuses
    ):
        raise HTTPException(
            status_code=400,
            detail="Invalid roster entry status."
        )

    new_status = update_data.get(
        "status",
        entry.status
    )

    new_process_id = update_data.get(
        "process_id",
        entry.process_id
    )

    if new_status == "working":

        if new_process_id is None:
            raise HTTPException(
                status_code=400,
                detail="A working entry must have a process assigned."
            )

        process = db.query(Process).filter(
            Process.id == new_process_id,
            Process.is_active.is_(True)
        ).first()

        if not process:
            raise HTTPException(
                status_code=400,
                detail="Selected process does not exist or is inactive."
            )

        assignment = db.query(EmployeeAssignment).filter(
            EmployeeAssignment.employee_id == entry.employee_id,
            EmployeeAssignment.process_id == new_process_id,
            EmployeeAssignment.is_active.is_(True),
            EmployeeAssignment.assigned_from <= entry.work_date,
            (
                EmployeeAssignment.assigned_until.is_(None)
                | (
                    EmployeeAssignment.assigned_until
                    >= entry.work_date
                )
            )
        ).first()

        if not assignment:
            raise HTTPException(
                status_code=400,
                detail=(
                    "This employee is not actively assigned "
                    "to the selected process on this date."
                )
            )

    new_shift_start = update_data.get(
        "shift_start",
        entry.shift_start
    )

    new_shift_end = update_data.get(
        "shift_end",
        entry.shift_end
    )

    if (
        new_shift_start is not None
        and new_shift_end is not None
        and new_shift_end <= new_shift_start
    ):
        raise HTTPException(
            status_code=400,
            detail="Shift end time must be later than shift start time."
        )

    try:
        for field, value in update_data.items():
            setattr(entry, field, value)

        db.flush()

        validation_result = validate_roster(
            db=db,
            roster_id=roster_id
        )

        if validation_result is None:
            raise RuntimeError(
                "Unable to validate the updated roster."
            )

        db.commit()
        db.refresh(entry)

        return {
            "message": "Roster entry updated successfully.",
            "updated_entry": {
                "id": entry.id,
                "roster_id": entry.roster_id,
                "employee_id": entry.employee_id,
                "process_id": entry.process_id,
                "work_date": entry.work_date.isoformat(),
                "status": entry.status,
                "shift_start": (
                    entry.shift_start.isoformat()
                    if entry.shift_start else None
                ),
                "shift_end": (
                    entry.shift_end.isoformat()
                    if entry.shift_end else None
                ),
                "notes": entry.notes
            },
            "validation": validation_result
        }

    except HTTPException:
        db.rollback()
        raise

    except Exception as error:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail=f"Unable to update roster entry: {str(error)}"
        )
