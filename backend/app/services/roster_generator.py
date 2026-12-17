import calendar
from collections import defaultdict
from datetime import date

from sqlalchemy.orm import Session

from app.models.employee import Employee
from app.models.brand import Brand
from app.models.process import Process
from app.models.assignment import EmployeeAssignment
from app.models.operating_rule import OperatingRule
from app.models.weekly_off import WeeklyOff
from app.models.availability import Availability
from app.models.holiday import Holiday


def generate_monthly_entries(db: Session, year: int, month: int):
    """
    Build roster entries for one month.

    This function does not save anything to the database.
    It returns:
        entries: proposed roster entries
        conflicts: scheduling issues found
        summary: generation statistics
    """

    if month < 1 or month > 12:
        raise ValueError("Month must be between 1 and 12.")

    first_day = date(year, month, 1)
    last_day = date(year, month, calendar.monthrange(year, month)[1])

    entries = []
    conflicts = []

    # -------------------------------------------------
    # 1. FETCH ACTIVE EMPLOYEES, PROCESSES AND ASSIGNMENTS
    # -------------------------------------------------

    employees = db.query(Employee).filter(
        Employee.is_active == True
    ).all()

    employee_map = {employee.id: employee for employee in employees}

    processes = (
        db.query(Process)
        .join(Brand, Process.brand_id == Brand.id)
        .filter(
            Process.is_active == True,
            Brand.is_active == True
        )
        .all()
    )

    process_map = {process.id: process for process in processes}

    assignments = db.query(EmployeeAssignment).filter(
        EmployeeAssignment.is_active == True,
        EmployeeAssignment.assigned_from <= last_day,
    ).all()

    assignments_by_process = defaultdict(list)

    for assignment in assignments:
        if assignment.employee_id not in employee_map:
            continue

        if assignment.process_id not in process_map:
            continue

        if (
            assignment.assigned_until is not None
            and assignment.assigned_until < first_day
        ):
            continue

        assignments_by_process[assignment.process_id].append(assignment)

    # -------------------------------------------------
    # 2. FETCH OPERATING RULES
    # -------------------------------------------------

    rules = db.query(OperatingRule).filter(
        OperatingRule.is_active == True,
        OperatingRule.effective_from <= last_day,
    ).all()

    rules_by_process = defaultdict(list)

    for rule in rules:
        if (
            rule.effective_until is not None
            and rule.effective_until < first_day
        ):
            continue

        rules_by_process[rule.process_id].append(rule)

    # -------------------------------------------------
    # 3. FETCH WEEKLY OFFS
    # -------------------------------------------------

    weekly_offs = db.query(WeeklyOff).all()

    weekly_off_days = defaultdict(set)

    for weekly_off in weekly_offs:
        weekly_off_days[weekly_off.employee_id].add(
            weekly_off.day_of_week
        )

    # -------------------------------------------------
    # 4. FETCH APPROVED AVAILABILITY RECORDS
    # -------------------------------------------------

    availability_records = db.query(Availability).filter(
        Availability.status == "approved",
        Availability.start_date <= last_day,
        Availability.end_date >= first_day,
    ).all()

    availability_by_employee = defaultdict(list)

    for record in availability_records:
        availability_by_employee[record.employee_id].append(record)

    # -------------------------------------------------
    # 5. FETCH PUBLIC HOLIDAYS
    # -------------------------------------------------

    holidays = db.query(Holiday).filter(
        Holiday.is_active == True,
        Holiday.holiday_date >= first_day,
        Holiday.holiday_date <= last_day,
    ).all()

    holiday_dates = {
        holiday.holiday_date for holiday in holidays
    }

    # -------------------------------------------------
    # 6. TRACK EMPLOYEE WORKLOAD
    # -------------------------------------------------

    monthly_workload = defaultdict(int)

    # -------------------------------------------------
    # 7. PROCESS EACH DATE
    # -------------------------------------------------

    for day_number in range(1, last_day.day + 1):

        current_date = date(year, month, day_number)

        daily_workload = defaultdict(int)
        employee_brands_assigned_today = defaultdict(set)

        # Determine why each employee is unavailable today.
        blocked_employees = {}

        for employee_id in employee_map:

            approved_records = [
                record
                for record in availability_by_employee[employee_id]
                if record.start_date <= current_date <= record.end_date
            ]

            # Approved availability takes priority over weekly off.
            if approved_records:
                record = approved_records[0]

                if record.availability_type == "planned_leave":
                    blocked_employees[employee_id] = "leave"

                elif record.availability_type == "comp_off":
                    blocked_employees[employee_id] = "comp_off"

                else:
                    blocked_employees[employee_id] = "unavailable"

            elif current_date.weekday() in weekly_off_days[employee_id]:
                blocked_employees[employee_id] = "weekly_off"

        # -------------------------------------------------
        # 8. FIND OPEN PROCESSES AND ASSIGN EMPLOYEES
        # -------------------------------------------------

        for process_id, process in process_map.items():

            matching_rules = [
                rule
                for rule in rules_by_process[process_id]
                if (
                    rule.effective_from <= current_date
                    and (
                        rule.effective_until is None
                        or rule.effective_until >= current_date
                    )
                )
            ]

            if len(matching_rules) == 0:
                conflicts.append({
                    "date": str(current_date),
                    "type": "missing_operating_rule",
                    "process_id": process_id,
                    "message": (
                        f"No active operating rule for process "
                        f"{process.name}."
                    )
                })
                continue

            if len(matching_rules) > 1:
                conflicts.append({
                    "date": str(current_date),
                    "type": "overlapping_operating_rules",
                    "process_id": process_id,
                    "message": (
                        f"Multiple operating rules apply to "
                        f"process {process.name}."
                    )
                })
                continue

            rule = matching_rules[0]

            # Check whether this process operates today.
            if current_date.weekday() not in rule.operating_days:
                continue

            if (
                current_date in holiday_dates
                and rule.exclude_public_holidays
            ):
                continue

            weekday_requirements = (
                rule.minimum_staff_by_weekday or {}
            )

            required_staff = weekday_requirements.get(
                str(current_date.weekday()),
                weekday_requirements.get(
                    current_date.weekday(),
                    rule.minimum_staff
                )
            )

            # Find assigned employees who are available today.
            eligible_assignments = []

            for assignment in assignments_by_process[process_id]:

                if not (
                    assignment.assigned_from <= current_date
                    and (
                        assignment.assigned_until is None
                        or assignment.assigned_until >= current_date
                    )
                ):
                    continue

                employee_id = assignment.employee_id

                if employee_id in blocked_employees:
                    continue
                
                # An employee can only be assigned to one process per day
                # in the current scheduling version.
                brand_id = process.brand_id

                assigned_brands = employee_brands_assigned_today[employee_id]

                if assigned_brands and brand_id not in assigned_brands:
                    continue

                eligible_assignments.append(employee_id)

            # Remove duplicates if any.
            eligible_employee_ids = list(set(eligible_assignments))

            # Balance workload deterministically.
            eligible_employee_ids.sort(
                key=lambda employee_id: (
                    daily_workload[employee_id],
                    monthly_workload[employee_id],
                    employee_id
                )
            )

            selected_employees = eligible_employee_ids[:required_staff]

            # Create proposed working entries.
            for employee_id in selected_employees:

                entries.append({
                    "employee_id": employee_id,
                    "process_id": process_id,
                    "work_date": current_date,
                    "status": "working",
                    "shift_start": None,
                    "shift_end": None,
                    "notes": "Automatically assigned",
                })

                daily_workload[employee_id] += 1
                monthly_workload[employee_id] += 1

                employee_brands_assigned_today[employee_id].add(
                    process.brand_id
                )

            # Report staffing shortages.
            if len(selected_employees) < required_staff:

                shortage = required_staff - len(selected_employees)

                conflicts.append({
                    "date": str(current_date),
                    "type": "insufficient_staff",
                    "process_id": process_id,
                    "required_staff": required_staff,
                    "available_staff": len(selected_employees),
                    "shortage": shortage,
                    "message": (
                        f"Process {process.name} requires "
                        f"{required_staff} employees but only "
                        f"{len(selected_employees)} are available."
                    )
                })

        # -------------------------------------------------
        # 9. CREATE NON-WORKING ENTRIES
        # -------------------------------------------------

        for employee_id in employee_map:

            if employee_brands_assigned_today[employee_id]:
                continue

            if employee_id in blocked_employees:

                entries.append({
                    "employee_id": employee_id,
                    "process_id": None,
                    "work_date": current_date,
                    "status": blocked_employees[employee_id],
                    "shift_start": None,
                    "shift_end": None,
                    "notes": "Automatically generated non-working day",
                })

                continue

            # Mark the holiday only when no process assigned
            # to the employee required them to work.
            if current_date in holiday_dates:

                entries.append({
                    "employee_id": employee_id,
                    "process_id": None,
                    "work_date": current_date,
                    "status": "holiday",
                    "shift_start": None,
                    "shift_end": None,
                    "notes": "Public holiday",
                })

    # -------------------------------------------------
    # 10. GENERATION SUMMARY
    # -------------------------------------------------

    summary = {
        "year": year,
        "month": month,
        "total_days": last_day.day,
        "active_employees": len(employees),
        "active_processes": len(processes),
        "working_entries": sum(
            1 for entry in entries
            if entry["status"] == "working"
        ),
        "non_working_entries": sum(
            1 for entry in entries
            if entry["status"] != "working"
        ),
        "total_conflicts": len(conflicts),
        "employees_with_assignments": len({
            assignment.employee_id
            for assignment in assignments
        }),
    }

    return {
        "entries": entries,
        "conflicts": conflicts,
        "summary": summary,
    }
