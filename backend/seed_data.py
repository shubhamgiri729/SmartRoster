
from datetime import date

from app.database import SessionLocal

from app.models.pod import Pod
from app.models.employee import Employee
from app.models.brand import Brand
from app.models.process import Process
from app.models.assignment import EmployeeAssignment
from app.models.operating_rule import OperatingRule
from app.models.weekly_off import WeeklyOff
from app.models.availability import Availability
from app.models.holiday import Holiday


def get_or_create(db, model, filters, defaults=None):
    record = db.query(model).filter_by(**filters).first()

    if record:
        return record, False

    values = {**filters, **(defaults or {})}
    record = model(**values)
    db.add(record)
    db.flush()

    return record, True


def seed_data():
    db = SessionLocal()

    try:
        print("Starting Smart Roster sample data setup...")

        # -------------------------------------------------
        # 1. CREATE PODS
        # -------------------------------------------------

        pod_data = [
            ("Customer Support", "POD-CS"),
            ("Technical Operations", "POD-TO"),
            ("Finance Operations", "POD-FO"),
            ("Quality Management", "POD-QM"),
            ("Business Operations", "POD-BO"),
        ]

        pods = {}

        for name, code in pod_data:
            pod, _ = get_or_create(
                db,
                Pod,
                {"code": code},
                {"name": name, "is_active": True}
            )
            pods[code] = pod

        db.flush()

        # -------------------------------------------------
        # 2. CREATE 30 EMPLOYEES
        # -------------------------------------------------

        first_names = [
            "Aarav", "Vivaan", "Aditya", "Vihaan", "Arjun",
            "Reyansh", "Krishna", "Ishaan", "Shaurya", "Atharv",
            "Ananya", "Diya", "Saanvi", "Aadhya", "Myra",
            "Aarohi", "Anika", "Kiara", "Riya", "Ira",
            "Kabir", "Rohan", "Dev", "Kunal", "Rahul",
            "Priya", "Neha", "Meera", "Sneha", "Pooja",
        ]

        last_names = [
            "Sharma", "Patel", "Verma", "Mehta", "Gupta",
            "Shah", "Joshi", "Rao", "Kumar", "Nair",
        ]

        pod_codes = list(pods.keys())
        employees = {}

        for index in range(30):
            employee_number = index + 1
            employee_code = f"EMP{employee_number:03d}"

            employee, _ = get_or_create(
                db,
                Employee,
                {"employee_code": employee_code},
                {
                    "first_name": first_names[index],
                    "last_name": last_names[index % len(last_names)],
                    "email": f"{employee_code.lower()}@example.com",
                    "phone": f"900000{employee_number:04d}",
                    "pod_id": pods[
                        pod_codes[index % len(pod_codes)]
                    ].id,
                    "is_pod_lead": index in [0, 6, 12, 18, 24],
                    "is_active": True,
                }
            )

            employees[employee_code] = employee

        db.flush()

        # -------------------------------------------------
        # 3. CREATE 10 BRANDS AND 20 PROCESSES
        # -------------------------------------------------

        brand_data = [
            ("Alpha Retail", "BR-ALPHA"),
            ("Bright Finance", "BR-BRIGHT"),
            ("Core Services", "BR-CORE"),
            ("Delta Healthcare", "BR-DELTA"),
            ("Evergreen Foods", "BR-EVERGREEN"),
            ("Fusion Logistics", "BR-FUSION"),
            ("Global Connect", "BR-GLOBAL"),
            ("Horizon Media", "BR-HORIZON"),
            ("Innova Solutions", "BR-INNOVA"),
            ("Jupiter Commerce", "BR-JUPITER"),
        ]

        brands = {}
        processes = {}

        for index, (name, code) in enumerate(brand_data, start=1):
            brand, _ = get_or_create(
                db,
                Brand,
                {"code": code},
                {"name": name, "is_active": True}
            )

            brands[code] = brand
            db.flush()

            for process_number in [1, 2]:
                process_code = f"P{process_number}"

                process, _ = get_or_create(
                    db,
                    Process,
                    {
                        "brand_id": brand.id,
                        "code": process_code,
                    },
                    {
                        "name": (
                            "Customer Processing"
                            if process_number == 1
                            else "Quality Verification"
                        ),
                        "is_active": True,
                    }
                )

                processes[(code, process_code)] = process

        db.flush()

        # -------------------------------------------------
        # 4. CREATE EMPLOYEE-PROCESS ASSIGNMENTS
        # -------------------------------------------------

        assignments_to_create = []

        # Eight brands: one dedicated employee per brand.
        for brand_index in range(1, 9):
            brand_code = brand_data[brand_index - 1][1]
            employee_code = f"EMP{brand_index:03d}"

            for process_number in [1, 2]:
                process = processes[(brand_code, f"P{process_number}")]

                assignments_to_create.append(
                    (employee_code, process.id)
                )

        # Innova: EMP009 and EMP010 share P1.
        # EMP010 and EMP011 share P2.
        assignments_to_create.extend([
            ("EMP009", processes[("BR-INNOVA", "P1")].id),
            ("EMP010", processes[("BR-INNOVA", "P1")].id),
            ("EMP010", processes[("BR-INNOVA", "P2")].id),
            ("EMP011", processes[("BR-INNOVA", "P2")].id),
        ])

        # Jupiter: EMP012 and EMP013 share P1.
        # EMP013 and EMP014 share P2.
        assignments_to_create.extend([
            ("EMP012", processes[("BR-JUPITER", "P1")].id),
            ("EMP013", processes[("BR-JUPITER", "P1")].id),
            ("EMP013", processes[("BR-JUPITER", "P2")].id),
            ("EMP014", processes[("BR-JUPITER", "P2")].id),
        ])

        for employee_code, process_id in assignments_to_create:
            employee = employees[employee_code]

            existing = db.query(EmployeeAssignment).filter_by(
                employee_id=employee.id,
                process_id=process_id
            ).first()

            if not existing:
                db.add(
                    EmployeeAssignment(
                        employee_id=employee.id,
                        process_id=process_id,
                        assigned_from=date(2026, 1, 1),
                        assigned_until=None,
                        is_active=True,
                    )
                )

        db.flush()

        # -------------------------------------------------
        # 5. CREATE OPERATING RULES
        # -------------------------------------------------

        for (brand_code, process_code), process in processes.items():
            minimum_staff = 2 if brand_code in [
                "BR-INNOVA", "BR-JUPITER"
            ] else 1

            existing_rule = db.query(OperatingRule).filter_by(
                process_id=process.id,
                effective_from=date(2026, 1, 1)
            ).first()

            if not existing_rule:
                db.add(
                    OperatingRule(
                        process_id=process.id,
                        operating_days=[0, 1, 2, 3, 4, 5, 6],
                        exclude_public_holidays=True,
                        minimum_staff=minimum_staff,
                        minimum_staff_by_weekday=None,
                        effective_from=date(2026, 1, 1),
                        effective_until=None,
                        is_active=True,
                    )
                )

        # -------------------------------------------------
        # 6. CREATE WEEKLY OFFS FOR ALL EMPLOYEES
        # -------------------------------------------------

        for index in range(30):
            employee = employees[f"EMP{index + 1:03d}"]

            # Monday=0 through Sunday=6.
            off_day = index % 7

            existing_off = db.query(WeeklyOff).filter_by(
                employee_id=employee.id,
                day_of_week=off_day
            ).first()

            if not existing_off:
                db.add(
                    WeeklyOff(
                        employee_id=employee.id,
                        day_of_week=off_day
                    )
                )

        # -------------------------------------------------
        # 7. CREATE SAMPLE AVAILABILITY RECORDS
        # -------------------------------------------------

        availability_data = [
            (
                "EMP001", "planned_leave",
                date(2027, 1, 11), date(2027, 1, 13),
                "Annual planned leave", "approved"
            ),
            (
                "EMP009", "comp_off",
                date(2027, 1, 18), date(2027, 1, 18),
                "Comp-off day", "approved"
            ),
            (
                "EMP015", "planned_leave",
                date(2027, 1, 20), date(2027, 1, 22),
                "Leave awaiting approval", "pending"
            ),
        ]

        for (
            employee_code, availability_type,
            start_date, end_date, reason, status
        ) in availability_data:

            employee = employees[employee_code]

            existing = db.query(Availability).filter_by(
                employee_id=employee.id,
                availability_type=availability_type,
                start_date=start_date,
                end_date=end_date,
            ).first()

            if not existing:
                db.add(
                    Availability(
                        employee_id=employee.id,
                        availability_type=availability_type,
                        start_date=start_date,
                        end_date=end_date,
                        reason=reason,
                        status=status,
                    )
                )

        # -------------------------------------------------
        # 8. CREATE PUBLIC HOLIDAYS
        # -------------------------------------------------

        holiday_data = [
            (
                "Republic Day",
                date(2027, 1, 26),
                "National public holiday"
            ),
            (
                "Independence Day",
                date(2027, 8, 15),
                "National public holiday"
            ),
            (
                "Gandhi Jayanti",
                date(2027, 10, 2),
                "National public holiday"
            ),
        ]

        for name, holiday_date, description in holiday_data:
            existing = db.query(Holiday).filter_by(
                holiday_date=holiday_date
            ).first()

            if not existing:
                db.add(
                    Holiday(
                        name=name,
                        holiday_date=holiday_date,
                        description=description,
                        is_active=True,
                    )
                )

        db.commit()

        print("\nSample data created successfully!")
        print("----------------------------------")
        print("Pods: 5")
        print("Employees: 30")
        print("Brands: 10")
        print("Processes: 20")
        print("Employee-process assignments: 24")
        print("Weekly-off patterns: 30")
        print("Operating rules: 20")
        print("Availability records: 3")
        print("Public holidays: 3")
        print("----------------------------------")

    except Exception as error:
        db.rollback()
        print("Error while creating sample data:", error)
        raise

    finally:
        db.close()


if __name__ == "__main__":
    seed_data()
