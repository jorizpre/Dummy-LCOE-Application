"""SQLAlchemy engine, session management, table definition, and DB initialization."""

import logging
import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import (
    Column,
    Float,
    Integer,
    MetaData,
    Table,
    Text,
    create_engine,
)
from sqlalchemy.orm import Session

load_dotenv()

logger = logging.getLogger(__name__)

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./wind_cost.db")

# Resolve SQLite path to absolute to handle Windows/OneDrive paths
if DATABASE_URL.startswith("sqlite"):
    db_path = DATABASE_URL.replace("sqlite:///", "")
    abs_db_path = str(Path(db_path).resolve())
    DATABASE_URL = f"sqlite:///{abs_db_path}"

engine = create_engine(DATABASE_URL, echo=False)
metadata = MetaData()

projects_table = Table(
    "projects",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("project_name", Text, nullable=False),
    Column("country", Text, nullable=False),
    Column("year_commissioned", Integer, nullable=False),
    Column("capacity_mw", Float, nullable=False),
    Column("num_turbines", Integer, nullable=False),
    Column("water_depth_m", Float, nullable=False),
    Column("distance_to_shore_km", Float, nullable=False),
    Column("capex_million_eur", Float, nullable=False),
    Column("opex_million_eur_yr", Float, nullable=False),
    Column("capacity_factor", Float, nullable=False),
    Column("project_lifetime_yr", Integer, nullable=False),
)


def get_db():
    """Yield a database session, closing it after the request."""
    with Session(engine) as session:
        yield session


def init_db() -> None:
    """Create tables and seed data if empty."""
    metadata.create_all(engine)
    logger.info("Database tables created (if not already present)")

    from backend.seed_data import seed_if_empty

    seed_if_empty(engine, projects_table)
