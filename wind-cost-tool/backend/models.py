"""Pydantic models for API request/response schemas."""

from pydantic import BaseModel, Field


class ProjectSummary(BaseModel):
    """Minimal project info for populating the dropdown."""

    id: int
    project_name: str
    country: str
    capacity_mw: float


class ProjectDetail(BaseModel):
    """Full project data with all columns."""

    id: int
    project_name: str
    country: str
    year_commissioned: int
    capacity_mw: float
    num_turbines: int
    water_depth_m: float
    distance_to_shore_km: float
    capex_million_eur: float
    opex_million_eur_yr: float
    capacity_factor: float
    project_lifetime_yr: int


class CalculationRequest(BaseModel):
    """Parameters for triggering an LCOE calculation."""

    project_id: int = Field(..., gt=0, description="ID of the project to calculate")
    discount_rate: float = Field(
        ...,
        ge=0.01,
        le=0.30,
        description="Discount rate as a decimal (e.g., 0.08 for 8%)",
    )
    electricity_price_eur_mwh: float = Field(
        ...,
        ge=0.0,
        le=500.0,
        description="Electricity price in EUR/MWh (placeholder for future use)",
    )


class LCOEResult(BaseModel):
    """Levelized Cost of Energy calculation result for one project."""

    project_name: str
    lcoe_eur_mwh: float
    total_lifetime_cost_million_eur: float
    total_lifetime_energy_gwh: float
    capex_per_mw_million_eur: float
    annual_energy_gwh: float


class SensitivityPoint(BaseModel):
    """One point in a sensitivity analysis."""

    parameter_name: str
    parameter_value: float
    lcoe_eur_mwh: float


class CalculationResponse(BaseModel):
    """Full response to a calculation request."""

    selected_project: LCOEResult
    comparison: list[LCOEResult]
    sensitivity: list[SensitivityPoint]
