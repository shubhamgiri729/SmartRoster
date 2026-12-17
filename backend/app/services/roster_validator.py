
import calendar
from collections import defaultdict
from datetime import date
from types import SimpleNamespace

from sqlalchemy.orm import Session

from app.models.roster import Roster
from app.models.roster_entry import RosterEntry
from app.models.employee import Employee
from app.models.process import Process
from app.models.brand import Brand
from app.models.operating_rule import OperatingRule
from app.models.assignment import EmployeeAssignment
from app.models.weekly_off import WeeklyOff
from app.models.availability import Availability
from app.models.holiday import Holiday


def validate_roster(
    db: Session,
    roster_id: int = None,
    *,
    preview_entries=None,
    year: int = None,
    month: int = None
):
    """
    Validate either:
    1. A saved monthly roster using roster_id.
    2. Unsaved generated entries using preview_entries, year and month.

    Scheduling assumption:
    An employee may handle multiple processes within the same brand
    on the same day, but cannot handle multiple brands on the same day.
    """

    # -------------------------------------------------
    # 1. LOAD SAVED ROSTER OR PREVIEW ENTRIES
    # -------------------------------------------------

    if preview_entries is None:

        roster = db.query(Roster).filter(
            Roster.id == roster_id
        ).first()

        if not roster:
            return None

        entries = db.query(RosterEntry).filter(
            RosterEntry.roster_id == roster_id
        ).all()

    else:

        if year is None or month is None:
            raise ValueError(
                "Year and month are required for preview validation."
            )

        roster = SimpleNamespace(
            id=None,
            year=year,
            month=month
        )

        entries = [
            SimpleNamespace(**entry)
            for entry in preview_entries
        ]

    _, days_in_month = calendar.monthrange(
        roster.year,
        roster.month
    )

    first_day = date(
        roster.year,
        roster.month,
        1
    )

    last_day = date(
        roster.year,
        roster.month,
        days_in_month
    )

    # -------------------------------------------------
    # 2. FETCH DATABASE DATA
    # -------------------------------------------------

    employees = db.query(Employee).all()

    # Only processes belonging to active brands are considered.
    processes = (
        db.query(Process)
        .join(Brand, Process.brand_id == Brand.id)
        .filter(
            Process.is_active == True,
            Brand.is_active == True
        )
        .all()
    )

    rules = db.query(OperatingRule).filter(
        OperatingRule.is_active == True,
        OperatingRule.effective_from <= last_day
    ).all()

    assignments = db.query(EmployeeAssignment).filter(
        EmployeeAssignment.is_active == True,
        EmployeeAssignment.assigned_from <= last_day
    ).all()

    weekly_offs = db.query(WeeklyOff).all()

    approved_availability = db.query(Availability).filter(
        Availability.status == "approved",
        Availability.start_date <= last_day,
        Availability.end_date >= first_day
    ).all()

    holidays = db.query(Holiday).filter(
        Holiday.is_active == True,
        Holiday.holiday_date >= first_day,
        Holiday.holiday_date <= last_day
    ).all()

    # -------------------------------------------------
    # 3. PREPARE LOOKUP STRUCTURES
    # -------------------------------------------------

    employee_map = {
        employee.id: employee
        for employee in employees
    }

    process_map = {
        process.id: process
        for process in processes
    }

    rules_by_process = defaultdict(list)

    for rule in rules:

        if (
            rule.effective_until is not None
            and rule.effective_until < first_day
        ):
            continue

        rules_by_process[rule.process_id].append(rule)

    assignments_by_employee = defaultdict(list)

    for assignment in assignments:
        assignments_by_employee[
            assignment.employee_id
        ].append(assignment)

    weekly_off_map = defaultdict(set)

    for off in weekly_offs:
        weekly_off_map[off.employee_id].add(
            off.day_of_week
        )

    availability_by_employee = defaultdict(list)

    for record in approved_availability:
        availability_by_employee[
            record.employee_id
        ].append(record)

    holiday_dates = {
        holiday.holiday_date
        for holiday in holidays
    }

    # -------------------------------------------------
    # 4. ORGANISE ROSTER ENTRIES
    # -------------------------------------------------

    working_by_employee_date = defaultdict(list)
    working_by_process_date = defaultdict(list)

    conflicts = []

    def add_conflict(
        conflict_type,
        severity,
        message,
        work_date=None,
        employee_id=None,
        process_id=None,
        required_staff=None,
        actual_staff=None,
        recommended_action=None
    ):

        conflicts.append({
            "type": conflict_type,
            "severity": severity,
            "date": (
                work_date.isoformat()
                if work_date else None
            ),
            "employee_id": employee_id,
            "process_id": process_id,
            "required_staff": required_staff,
            "actual_staff": actual_staff,
            "message": message,
            "recommended_action": recommended_action
        })

    # -------------------------------------------------
    # PART 1: VALIDATE EXISTING WORKING ENTRIES
    # -------------------------------------------------

    for entry in entries:

        if entry.status != "working":
            continue

        if entry.process_id is None:

            add_conflict(
                "missing_process",
                "error",
                "A working roster entry does not have a process assigned.",
                entry.work_date,
                entry.employee_id,
                recommended_action=(
                    "Assign a valid process to this employee."
                )
            )

            continue

        employee = employee_map.get(entry.employee_id)
        process = process_map.get(entry.process_id)

        if not employee or not employee.is_active:

            add_conflict(
                "inactive_employee",
                "error",
                "A working entry belongs to an inactive or unavailable employee.",
                entry.work_date,
                entry.employee_id,
                entry.process_id,
                recommended_action=(
                    "Replace the employee with an active eligible employee."
                )
            )

        if not process:

            add_conflict(
                "inactive_process",
                "error",
                "A working entry belongs to an inactive or unavailable process.",
                entry.work_date,
                entry.employee_id,
                entry.process_id,
                recommended_action=(
                    "Move the assignment to an active process."
                )
            )

            continue

        working_by_employee_date[
            (entry.employee_id, entry.work_date)
        ].append(entry)

        working_by_process_date[
            (entry.process_id, entry.work_date)
        ].append(entry)

        # Check employee-process assignment validity.
        valid_assignment = any(
            assignment.process_id == entry.process_id
            and assignment.assigned_from <= entry.work_date
            and (
                assignment.assigned_until is None
                or assignment.assigned_until >= entry.work_date
            )
            for assignment in assignments_by_employee.get(
                entry.employee_id,
                []
            )
        )

        if not valid_assignment:

            add_conflict(
                "unauthorised_assignment",
                "error",
                "The employee is not actively assigned to this process on this date.",
                entry.work_date,
                entry.employee_id,
                entry.process_id,
                recommended_action=(
                    "Assign the employee to this process or select an eligible employee."
                )
            )

        # Check weekly off.
        if entry.work_date.weekday() in weekly_off_map.get(
            entry.employee_id,
            set()
        ):

            add_conflict(
                "weekly_off_violation",
                "error",
                "The employee is scheduled to work on their weekly off.",
                entry.work_date,
                entry.employee_id,
                entry.process_id,
                recommended_action=(
                    "Move the assignment or change the weekly-off arrangement."
                )
            )

        # Check approved availability.
        for availability in availability_by_employee.get(
            entry.employee_id,
            []
        ):

            if (
                availability.start_date
                <= entry.work_date
                <= availability.end_date
            ):

                add_conflict(
                    "availability_violation",
                    "error",
                    (
                        f"The employee is working during approved "
                        f"{availability.availability_type}."
                    ),
                    entry.work_date,
                    entry.employee_id,
                    entry.process_id,
                    recommended_action=(
                        "Remove the work assignment or review the approved availability request."
                    )
                )

        # Check operating rules.
        applicable_rules = [
            rule
            for rule in rules_by_process.get(
                entry.process_id,
                []
            )
            if (
                (
                    rule.effective_from is None
                    or rule.effective_from <= entry.work_date
                )
                and (
                    rule.effective_until is None
                    or rule.effective_until >= entry.work_date
                )
            )
        ]

        if len(applicable_rules) == 1:

            rule = applicable_rules[0]

            if entry.work_date.weekday() not in (
                rule.operating_days or []
            ):

                add_conflict(
                    "closed_day_violation",
                    "error",
                    "An employee is scheduled on a day when this process is closed.",
                    entry.work_date,
                    entry.employee_id,
                    entry.process_id,
                    recommended_action=(
                        "Remove the assignment or update the operating calendar."
                    )
                )

            if (
                entry.work_date in holiday_dates
                and rule.exclude_public_holidays
            ):

                add_conflict(
                    "holiday_violation",
                    "error",
                    "An employee is scheduled on a public holiday when this process should be closed.",
                    entry.work_date,
                    entry.employee_id,
                    entry.process_id,
                    recommended_action=(
                        "Remove the assignment or review the holiday operating rule."
                    )
                )

    # -------------------------------------------------
    # PART 2: CHECK EMPLOYEE DOUBLE-BOOKING
    # -------------------------------------------------

    for (employee_id, work_date), employee_entries in (
        working_by_employee_date.items()
    ):

        if len(employee_entries) <= 1:
            continue

        assigned_brands = set()

        for entry in employee_entries:

            process = process_map.get(entry.process_id)

            if process:
                assigned_brands.add(process.brand_id)

        # Different brands on the same day are not allowed.
        if len(assigned_brands) > 1:

            add_conflict(
                "double_booking",
                "error",
                (
                    "The employee is assigned to processes "
                    "across multiple brands on the same date."
                ),
                work_date,
                employee_id,
                recommended_action=(
                    "Keep the employee assigned to one brand per day "
                    "or arrange additional employee coverage."
                )
            )

        # Duplicate process entries are not allowed.
        process_ids = [
            entry.process_id
            for entry in employee_entries
        ]

        if len(process_ids) != len(set(process_ids)):

            add_conflict(
                "duplicate_work_entry",
                "error",
                "The employee has duplicate working entries for the same process and date.",
                work_date,
                employee_id,
                recommended_action=(
                    "Remove the duplicate roster entry."
                )
            )

    # -------------------------------------------------
    # PART 3: CHECK MINIMUM STAFFING
    # -------------------------------------------------

    for process in processes:

        process_rules = rules_by_process.get(
            process.id,
            []
        )

        for day_number in range(
            1,
            days_in_month + 1
        ):

            work_date = date(
                roster.year,
                roster.month,
                day_number
            )

            applicable_rules = [
                rule
                for rule in process_rules
                if (
                    (
                        rule.effective_from is None
                        or rule.effective_from <= work_date
                    )
                    and (
                        rule.effective_until is None
                        or rule.effective_until >= work_date
                    )
                )
            ]

            if len(applicable_rules) == 0:

                add_conflict(
                    "missing_operating_rule",
                    "error",
                    (
                        f"No active operating rule exists for "
                        f"process '{process.name}'."
                    ),
                    work_date,
                    process_id=process.id,
                    recommended_action=(
                        "Create an operating rule for this process and date."
                    )
                )

                continue

            if len(applicable_rules) > 1:

                add_conflict(
                    "overlapping_operating_rules",
                    "error",
                    (
                        f"Multiple active operating rules apply "
                        f"to process '{process.name}'."
                    ),
                    work_date,
                    process_id=process.id,
                    recommended_action=(
                        "Review effective dates and keep only one applicable rule."
                    )
                )

                continue

            rule = applicable_rules[0]

            # Ignore days when the process is closed.
            if work_date.weekday() not in (
                rule.operating_days or []
            ):
                continue

            if (
                work_date in holiday_dates
                and rule.exclude_public_holidays
            ):
                continue

            weekday_staffing = (
                rule.minimum_staff_by_weekday or {}
            )

            required_staff = weekday_staffing.get(
                str(work_date.weekday()),
                weekday_staffing.get(
                    work_date.weekday(),
                    rule.minimum_staff
                )
            )

            actual_employee_ids = {
                entry.employee_id
                for entry in working_by_process_date.get(
                    (process.id, work_date),
                    []
                )
            }

            actual_staff = len(actual_employee_ids)

            if actual_staff < required_staff:

                add_conflict(
                    "insufficient_staff",
                    "error",
                    (
                        f"Process '{process.name}' requires "
                        f"{required_staff} employees but only "
                        f"{actual_staff} are scheduled."
                    ),
                    work_date,
                    process_id=process.id,
                    required_staff=required_staff,
                    actual_staff=actual_staff,
                    recommended_action=(
                        "Assign additional eligible employees or review the minimum staffing rule."
                    )
                )

    # -------------------------------------------------
    # PART 4: PREPARE VALIDATION SUMMARY
    # -------------------------------------------------

    error_count = sum(
        1
        for conflict in conflicts
        if conflict["severity"] == "error"
    )

    warning_count = sum(
        1
        for conflict in conflicts
        if conflict["severity"] == "warning"
    )

    conflict_summary = {}

    for conflict in conflicts:

        conflict_type = conflict["type"]

        conflict_summary[conflict_type] = (
            conflict_summary.get(conflict_type, 0) + 1
        )

    return {
        "roster_id": roster.id,
        "year": roster.year,
        "month": roster.month,
        "is_valid": error_count == 0,
        "total_conflicts": len(conflicts),
        "error_count": error_count,
        "warning_count": warning_count,
        "conflict_summary": conflict_summary,
        "conflicts": conflicts
    }
