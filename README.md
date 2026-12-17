# Smart Roster Management System

A full-stack, browser-based workforce roster management application built using **React, FastAPI, SQLAlchemy and TiDB Cloud**. The system helps organizations manage employees, operational pods, brands, processes, availability and monthly work schedules while identifying staffing conflicts and coverage gaps.

## 1. Project Overview

The Smart Roster Management System is designed to simplify monthly employee scheduling across multiple brands, processes and operational pods.

It supports organizations with both dedicated employees and shared workforce arrangements. A deterministic scheduling engine generates monthly rosters using employee assignments, operating rules, weekly offs, approved leave, compensatory offs and public holidays.

The system also provides conflict validation and manual roster editing so administrators can review and correct generated schedules.

## 2. Technology Stack

| Layer | Technology |
|---|---|
| Frontend | React, Vite, Tailwind CSS |
| Backend | Python, FastAPI |
| Database | TiDB Cloud (MySQL compatible) |
| ORM | SQLAlchemy |
| Database migrations | Alembic |
| Database driver | PyMySQL |
| API communication | Axios |
| Deployment | Render / free hosting services |

## 3. Main Features

- Employee management with activation and deactivation.
- Operational pod management.
- Brand and process management.
- Employee-to-process assignments.
- Configurable operating rules and minimum staffing.
- Employee weekly-off management.
- Planned leave, comp-off and unavailability management.
- Public holiday management.
- Monthly roster generation.
- Company, pod, brand, process and employee roster views.
- Manual roster modifications.
- Automatic conflict detection and validation.
- Staffing coverage analysis.

## 4. Database Design

The database contains 11 primary tables:

1. `pods` – Operational teams and pods.
2. `employees` – Employee information and pod association.
3. `brands` – Brands supported by the organization.
4. `processes` – Processes belonging to brands.
5. `employee_assignments` – Employee-to-process assignments.
6. `operating_rules` – Process operating days and staffing requirements.
7. `weekly_offs` – Employee weekly-off patterns.
8. `employee_availability` – Planned leaves, comp-offs and unavailability.
9. `public_holidays` – Organization-wide public holidays.
10. `rosters` – Monthly roster records.
11. `roster_entries` – Daily employee schedule entries.

The relational structure supports one-to-many relationships between brands and processes, pods and employees, and rosters and roster entries. Employee-process assignments support both dedicated and shared workforce arrangements.

## 5. Scheduling Algorithm

The roster generator follows a deterministic rule-based approach.

The main steps are:

1. Retrieve active employees, processes, assignments and operating rules.
2. Retrieve employee weekly offs, approved availability records and public holidays.
3. Iterate through every date in the requested month.
4. Determine which employees are unavailable on that date.
5. Check whether each process is scheduled to operate.
6. Determine the required staffing level for each process.
7. Identify eligible employees based on active assignments and availability.
8. Prioritize employees with lower daily and monthly workloads.
9. Allocate employees without assigning the same employee to multiple processes on the same date.
10. Record staffing shortages and other scheduling conflicts.

The generator produces predictable results based on the configured rules and available workforce.

## 6. Conflict Detection and Validation

The roster validator checks for:

- Processes without sufficient staffing.
- Missing or overlapping operating rules.
- Employees assigned to inactive processes.
- Employees working on weekly offs.
- Employees working during approved leave or unavailability.
- Assignments outside their effective dates.
- Duplicate or overlapping employee allocations.
- Work scheduled on closed days or excluded public holidays.

Conflicts include severity, date, affected records and recommended corrective actions.

Administrators can manually modify roster entries and run validation again to check whether the changes have introduced or resolved conflicts.

## 7. Key Design Decisions

**Single-resource and multi-resource processes**

A process with one required employee can be handled by a dedicated employee. Processes requiring multiple employees can use shared workforce assignments, provided enough eligible employees are available.

**When an employee handling all processes becomes unavailable**

The generator excludes that employee from the eligible workforce for the unavailable dates. If no alternative assigned employee is available, the validator reports a staffing shortage rather than silently assigning an unqualified employee.

**Insufficient staffing**

The system records the actual available staffing against the configured minimum staffing requirement and reports coverage gaps.

**Automation and human control**

Roster generation is automated, but administrators retain control through manual editing and subsequent validation.

**Scaling to twice the workforce**

The system uses relational database indexing, filtered database queries and date-based scheduling. Further scaling can be achieved through query optimization, background roster-generation jobs, pagination and workload distribution.

## 8. Sample Dataset and Assumptions

The development dataset contains:

- 30 fictional employees.
- 5 operational pods.
- 10 brands.
- 20 processes.
- 24 employee-process assignments.
- 20 operating rules.
- 30 weekly-off records.
- 3 employee availability records.
- 3 public holidays.

The sample data demonstrates both dedicated and shared employee arrangements.

Operating rules and staffing requirements are configurable. The sample dataset is fictional and is intended for demonstration and testing.

## 9. Local Installation

### Prerequisites

- Python 3.11 or later.
- Node.js and npm.
- TiDB Cloud account or a compatible MySQL database.
- Git.

### Backend Setup

Navigate to the backend directory:

```bash
cd backend
```

Create and activate a virtual environment:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Configure the backend environment variables in `backend/.env`:

```env
APP_NAME=Smart Roster Management System
APP_ENV=development

DB_HOST=your_database_host
DB_PORT=4000
DB_NAME=smart_roster_dev
DB_USER=your_database_username
DB_PASSWORD=your_database_password

CORS_ORIGINS=http://localhost:5173
```

Run database migrations:

```bash
alembic upgrade head
```

To insert the demonstration dataset:

```bash
python seed_data.py
```

Start the backend:

```bash
uvicorn app.main:app --reload
```

Backend URL: `http://127.0.0.1:8000`

Development API documentation: `http://127.0.0.1:8000/docs`

### Frontend Setup

Open another terminal:

```bash
cd frontend
npm install
```

Configure `frontend/.env`:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000/api
```

Start the frontend:

```bash
npm run dev
```

Frontend URL: `http://localhost:5173`

Create a production build:

```bash
npm run build
```

## 10. Environment and Security

- Database credentials are stored in environment variables.
- Actual `.env` files are excluded from version control.
- `.env.example` files provide configuration templates.
- CORS origins are configurable.
- Production API documentation can be disabled through application configuration.

Database credentials must never be committed to the repository.

## 11. Current Limitations and Future Improvements

Potential improvements include:

- Role-based authentication and authorization.
- Fairness-based weekly-off allocation.
- Employee scheduling preferences.
- Automatic roster regeneration.
- Roster versioning and approval workflows.
- Alternative staffing recommendations.
- Shift management, including overnight shifts.
- Notifications and downloadable roster reports.
- Background scheduling for larger workforces.

## 12. Project Objective

The project demonstrates practical full-stack development, relational database modelling, deterministic scheduling, API integration, business-rule validation and human-controlled automation for workforce management.