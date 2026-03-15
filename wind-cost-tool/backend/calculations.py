"""Pure business logic for LCOE, sensitivity analysis, and project comparison."""

import logging

logger = logging.getLogger(__name__)

HOURS_PER_YEAR = 8760


def calculate_lcoe(
    project_name: str,
    capacity_mw: float,
    capacity_factor: float,
    capex_million_eur: float,
    opex_million_eur_yr: float,
    project_lifetime_yr: int,
    discount_rate: float,
) -> dict:
    """Calculate Levelized Cost of Energy for a single project.

    Returns a dict with all LCOEResult fields.
    """
    annual_energy_mwh = capacity_mw * capacity_factor * HOURS_PER_YEAR
    annual_energy_gwh = annual_energy_mwh / 1000.0

    # Discounted costs: CAPEX (year 0) + sum of discounted OPEX
    total_opex_discounted = sum(
        opex_million_eur_yr / (1 + discount_rate) ** year
        for year in range(1, project_lifetime_yr + 1)
    )
    total_lifetime_cost = capex_million_eur + total_opex_discounted

    # Discounted energy
    total_energy_discounted_mwh = sum(
        annual_energy_mwh / (1 + discount_rate) ** year
        for year in range(1, project_lifetime_yr + 1)
    )
    total_lifetime_energy_gwh = total_energy_discounted_mwh / 1000.0

    # LCOE in EUR/MWh (convert million EUR to EUR)
    lcoe = (total_lifetime_cost * 1e6) / total_energy_discounted_mwh

    return {
        "project_name": project_name,
        "lcoe_eur_mwh": round(lcoe, 2),
        "total_lifetime_cost_million_eur": round(total_lifetime_cost, 2),
        "total_lifetime_energy_gwh": round(total_lifetime_energy_gwh, 2),
        "capex_per_mw_million_eur": round(capex_million_eur / capacity_mw, 4),
        "annual_energy_gwh": round(annual_energy_gwh, 2),
    }


def calculate_sensitivity(
    project_name: str,
    capacity_mw: float,
    capacity_factor: float,
    capex_million_eur: float,
    opex_million_eur_yr: float,
    project_lifetime_yr: int,
) -> list[dict]:
    """Run LCOE across discount rates from 4% to 12% in 0.5% steps."""
    points = []
    # 0.04, 0.045, 0.05, ..., 0.12 => 17 points
    rate = 0.04
    while rate <= 0.1201:
        result = calculate_lcoe(
            project_name=project_name,
            capacity_mw=capacity_mw,
            capacity_factor=capacity_factor,
            capex_million_eur=capex_million_eur,
            opex_million_eur_yr=opex_million_eur_yr,
            project_lifetime_yr=project_lifetime_yr,
            discount_rate=rate,
        )
        points.append(
            {
                "parameter_name": "discount_rate",
                "parameter_value": round(rate, 4),
                "lcoe_eur_mwh": result["lcoe_eur_mwh"],
            }
        )
        rate += 0.005
        rate = round(rate, 4)  # Avoid floating point drift

    return points


def calculate_comparison(
    all_projects: list[dict],
    discount_rate: float,
) -> list[dict]:
    """Run LCOE for all projects at the given discount rate."""
    results = []
    for project in all_projects:
        result = calculate_lcoe(
            project_name=project["project_name"],
            capacity_mw=project["capacity_mw"],
            capacity_factor=project["capacity_factor"],
            capex_million_eur=project["capex_million_eur"],
            opex_million_eur_yr=project["opex_million_eur_yr"],
            project_lifetime_yr=project["project_lifetime_yr"],
            discount_rate=discount_rate,
        )
        results.append(result)

    return results
