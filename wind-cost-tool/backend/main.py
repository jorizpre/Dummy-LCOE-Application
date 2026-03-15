"""FastAPI application with endpoints for the Wind Cost Estimation Tool."""

import logging

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from backend.calculations import (
    calculate_comparison,
    calculate_lcoe,
    calculate_sensitivity,
)
from backend.database import get_db, init_db
from backend.logging_config import setup_logging
from backend.models import (
    CalculationRequest,
    CalculationResponse,
    LCOEResult,
    ProjectDetail,
    ProjectSummary,
    SensitivityPoint,
)
from backend.queries import get_all_projects, get_all_projects_summary, get_project_by_id

app = FastAPI(title="Wind Cost Estimation API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

logger = logging.getLogger(__name__)


@app.on_event("startup")
def startup() -> None:
    """Initialize logging and database on app startup."""
    setup_logging()
    logger.info("Starting Wind Cost Estimation API")
    init_db()
    logger.info("Database initialized")


@app.get("/health")
def health_check() -> dict:
    """Health check endpoint."""
    return {"status": "ok"}


@app.get("/projects", response_model=list[ProjectSummary])
def list_projects(db: Session = Depends(get_db)) -> list[dict]:
    """Return minimal project info for populating the dropdown."""
    return get_all_projects_summary(db)


@app.get("/projects/{project_id}", response_model=ProjectDetail)
def get_project(project_id: int, db: Session = Depends(get_db)) -> dict:
    """Return full project data for a single project."""
    project = get_project_by_id(db, project_id)
    if project is None:
        raise HTTPException(
            status_code=404,
            detail=f"Project with id {project_id} not found",
        )
    return project


@app.post("/calculate", response_model=CalculationResponse)
def calculate(
    request: CalculationRequest,
    db: Session = Depends(get_db),
) -> dict:
    """Run LCOE calculation, comparison, and sensitivity analysis."""
    project = get_project_by_id(db, request.project_id)
    if project is None:
        raise HTTPException(
            status_code=404,
            detail=f"Project with id {request.project_id} not found",
        )

    try:
        # Calculate LCOE for the selected project
        selected_result = calculate_lcoe(
            project_name=project["project_name"],
            capacity_mw=project["capacity_mw"],
            capacity_factor=project["capacity_factor"],
            capex_million_eur=project["capex_million_eur"],
            opex_million_eur_yr=project["opex_million_eur_yr"],
            project_lifetime_yr=project["project_lifetime_yr"],
            discount_rate=request.discount_rate,
        )

        # Calculate comparison for all projects
        all_projects = get_all_projects(db)
        comparison = calculate_comparison(all_projects, request.discount_rate)

        # Calculate sensitivity for the selected project
        sensitivity = calculate_sensitivity(
            project_name=project["project_name"],
            capacity_mw=project["capacity_mw"],
            capacity_factor=project["capacity_factor"],
            capex_million_eur=project["capex_million_eur"],
            opex_million_eur_yr=project["opex_million_eur_yr"],
            project_lifetime_yr=project["project_lifetime_yr"],
        )

        return {
            "selected_project": selected_result,
            "comparison": comparison,
            "sensitivity": sensitivity,
        }

    except Exception:
        logger.exception("Calculation failed for project %s", request.project_id)
        raise HTTPException(
            status_code=500,
            detail="An error occurred during calculation",
        )
