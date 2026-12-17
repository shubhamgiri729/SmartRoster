
import os

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.database import engine

from app.api import pods
from app.api import employees
from app.api import brands
from app.api import processes
from app.api import assignments
from app.api import operating_rules
from app.api import weekly_offs
from app.api import availability
from app.api import holidays
from app.api import roster as rosters


# Load environment variables
load_dotenv()

APP_ENV = os.getenv("APP_ENV", "development").lower()

# Disable API documentation in production
is_production = APP_ENV == "production"

app = FastAPI(
    title="Smart Roster Management API",
    description="API for employee and monthly roster management",
    version="1.0.0",
    docs_url=None if is_production else "/docs",
    redoc_url=None if is_production else "/redoc",
    openapi_url=None if is_production else "/openapi.json"
)


# CORS configuration
cors_origins = [
    origin.strip()
    for origin in os.getenv(
        "CORS_ORIGINS",
        "http://localhost:5173"
    ).split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Register API routers
app.include_router(pods.router)
app.include_router(employees.router)
app.include_router(brands.router)
app.include_router(processes.router)
app.include_router(assignments.router)
app.include_router(operating_rules.router)
app.include_router(weekly_offs.router)
app.include_router(availability.router)
app.include_router(holidays.router)
app.include_router(rosters.router)


# Home endpoint
@app.get("/")
def home():
    return {
        "message": "Smart Roster Management API is running",
        "environment": APP_ENV
    }


# Application health check
@app.get("/health")
def health():
    return {
        "status": "healthy",
        "application": "Smart Roster Management System"
    }


# Database health check
@app.get("/health/db")
def database_health():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return {
            "status": "connected",
            "database": "MySQL",
            "message": "Database connection successful"
        }

    except SQLAlchemyError:
        return {
            "status": "error",
            "database": "MySQL",
            "message": "Database connection failed"
        }
