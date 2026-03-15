"""Database query functions using SQLAlchemy Core select() statements."""

import logging

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.database import projects_table

logger = logging.getLogger(__name__)


def get_all_projects_summary(db: Session) -> list[dict]:
    """Fetch minimal project info for dropdown population."""
    stmt = select(
        projects_table.c.id,
        projects_table.c.project_name,
        projects_table.c.country,
        projects_table.c.capacity_mw,
    ).order_by(projects_table.c.project_name)
    result = db.execute(stmt)
    return [dict(row._mapping) for row in result]


def get_project_by_id(db: Session, project_id: int) -> dict | None:
    """Fetch full project data by ID. Returns None if not found."""
    stmt = select(projects_table).where(projects_table.c.id == project_id)
    result = db.execute(stmt).first()
    if result is None:
        return None
    return dict(result._mapping)


def get_all_projects(db: Session) -> list[dict]:
    """Fetch all projects with full data for comparison."""
    stmt = select(projects_table).order_by(projects_table.c.project_name)
    result = db.execute(stmt)
    return [dict(row._mapping) for row in result]
