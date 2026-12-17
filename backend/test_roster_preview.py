
from collections import Counter
from datetime import date
import json

from app.database import SessionLocal
from app.services.roster_generator import generate_monthly_entries
from app.services.roster_validator import validate_roster


db = SessionLocal()

try:
    year = 2027
    month = 1

    # -----------------------------------------
    # 1. GENERATE PREVIEW
    # -----------------------------------------

    result = generate_monthly_entries(
        db=db,
        year=year,
        month=month
    )

    print("\n========== GENERATION SUMMARY ==========")

    print(
        json.dumps(
            result["summary"],
            indent=4,
            default=str
        )
    )

    # -----------------------------------------
    # 2. GENERATOR CONFLICTS
    # -----------------------------------------

    generator_counts = Counter(
        conflict["type"]
        for conflict in result["conflicts"]
    )

    print("\n========== GENERATOR CONFLICTS ==========")

    print(
        json.dumps(
            dict(generator_counts),
            indent=4
        )
    )

    # -----------------------------------------
    # 3. VALIDATE UNSAVED PREVIEW
    # -----------------------------------------

    validation = validate_roster(
        db=db,
        preview_entries=result["entries"],
        year=year,
        month=month
    )

    print("\n========== VALIDATION SUMMARY ==========")

    print(
        json.dumps(
            {
                "is_valid": validation["is_valid"],
                "total_conflicts": validation["total_conflicts"],
                "error_count": validation["error_count"],
                "warning_count": validation["warning_count"],
                "conflict_summary": validation["conflict_summary"]
            },
            indent=4
        )
    )

    # -----------------------------------------
    # 4. FIRST 10 VALIDATION CONFLICTS
    # -----------------------------------------

    print("\n========== FIRST 10 VALIDATION CONFLICTS ==========")

    for conflict in validation["conflicts"][:10]:

        print(
            f"Date: {conflict['date']} | "
            f"Type: {conflict['type']} | "
            f"Process ID: {conflict['process_id']} | "
            f"Message: {conflict['message']}"
        )

    # -----------------------------------------
    # 5. ALPHA RETAIL COVERAGE
    # -----------------------------------------

    print("\n========== ALPHA RETAIL COVERAGE ==========")

    alpha_process_ids = {1, 2}

    alpha_entries = [
        entry
        for entry in result["entries"]
        if entry["process_id"] in alpha_process_ids
        and entry["status"] == "working"
    ]

    alpha_daily = {}

    for entry in alpha_entries:

        work_date = entry["work_date"]

        alpha_daily.setdefault(
            work_date,
            set()
        ).add(entry["process_id"])

    for day in range(1, 32):

        work_date = date(year, month, day)

        covered = sorted(
            alpha_daily.get(
                work_date,
                set()
            )
        )

        print(
            work_date,
            "Processes covered:",
            covered
        )

    # -----------------------------------------
    # 6. SAFETY CONFIRMATION
    # -----------------------------------------

    print("\n========== PREVIEW SAFETY ==========")

    print("No roster records were saved or modified.")
    print("Existing January roster remains untouched.")

finally:
    db.close()
