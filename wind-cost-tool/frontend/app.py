"""Streamlit frontend for the Wind Farm Cost Estimator."""

import os

import pandas as pd
import plotly.express as px
import requests
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

API_URL = os.getenv("API_URL", "http://localhost:8000")

# Chart color constants
COLOR_PRIMARY = "#1f77b4"
COLOR_HIGHLIGHT = "#ff7f0e"
COLOR_SENSITIVITY = "#2ca02c"
COLOR_MARKER = "#d62728"

# --- Page configuration ---
st.set_page_config(
    page_title="Wind Farm Cost Estimator",
    page_icon="\U0001F30A",
    layout="wide",
)

st.title("Wind Farm Cost Estimator")


# --- Session state initialization ---
if "calculation_result" not in st.session_state:
    st.session_state.calculation_result = None
if "selected_project_id" not in st.session_state:
    st.session_state.selected_project_id = None


# --- Centralized API helper ---
def call_api(method: str, endpoint: str, json_data: dict | None = None) -> dict | list | None:
    """Make an API call with error handling. Returns parsed JSON or None on failure."""
    url = f"{API_URL}{endpoint}"
    try:
        if method == "GET":
            response = requests.get(url, timeout=10)
        elif method == "POST":
            response = requests.post(url, json=json_data, timeout=30)
        else:
            st.error(f"Unsupported HTTP method: {method}")
            return None
        response.raise_for_status()
        return response.json()
    except requests.ConnectionError:
        st.error(
            f"Cannot connect to the API at {API_URL}. "
            "Make sure the backend is running."
        )
        return None
    except requests.Timeout:
        st.error("The API request timed out. Please try again.")
        return None
    except requests.HTTPError as e:
        if e.response is not None and e.response.status_code == 404:
            st.error("The requested project was not found.")
        elif e.response is not None and e.response.status_code == 422:
            st.error("Invalid input parameters. Please check your values.")
        else:
            status = e.response.status_code if e.response is not None else "unknown"
            st.error(f"API error: {status}")
        return None


# --- Fetch project list (cached) ---
@st.cache_data(ttl=300)
def fetch_projects() -> list[dict]:
    """Fetch project list from API, returning empty list on failure."""
    result = call_api("GET", "/projects")
    return result if result is not None else []


projects = fetch_projects()

if not projects:
    st.sidebar.warning("No projects loaded. Is the backend running?")
    st.stop()


# --- Sidebar: Input Controls ---
st.sidebar.header("Input Parameters")

# Project selector
project_options = {
    p["id"]: f"{p['project_name']} ({p['country']}, {p['capacity_mw']:.0f} MW)"
    for p in projects
}
selected_id = st.sidebar.selectbox(
    "Select Project",
    options=list(project_options.keys()),
    format_func=lambda x: project_options[x],
)

# Discount rate slider
discount_rate_pct = st.sidebar.slider(
    "Discount Rate (%)",
    min_value=4.0,
    max_value=12.0,
    value=8.0,
    step=0.5,
)
discount_rate = discount_rate_pct / 100.0

# Electricity price
electricity_price = st.sidebar.number_input(
    "Electricity Price (EUR/MWh)",
    min_value=20.0,
    max_value=150.0,
    value=55.0,
    step=5.0,
)

# Calculate button
if st.sidebar.button("Run Calculation", type="primary", use_container_width=True):
    with st.spinner("Running LCOE calculations..."):
        result = call_api(
            "POST",
            "/calculate",
            json_data={
                "project_id": selected_id,
                "discount_rate": discount_rate,
                "electricity_price_eur_mwh": electricity_price,
            },
        )
        if result is not None:
            st.session_state.calculation_result = result
            st.session_state.selected_project_id = selected_id
            st.rerun()


# --- Main Area: Results ---
if st.session_state.calculation_result is None:
    st.info(
        "Select a project from the sidebar and click **Run Calculation** "
        "to see LCOE results, comparisons, and sensitivity analysis."
    )
    st.stop()

result = st.session_state.calculation_result
selected = result["selected_project"]

# Row 1: Key Metrics
st.divider()
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("LCOE", f"{selected['lcoe_eur_mwh']:.2f} EUR/MWh")
with col2:
    st.metric(
        "Total Lifetime Cost",
        f"{selected['total_lifetime_cost_million_eur']:,.1f} M\u20ac",
    )
with col3:
    st.metric(
        "Total Lifetime Energy",
        f"{selected['total_lifetime_energy_gwh']:,.1f} GWh",
    )
with col4:
    st.metric(
        "CAPEX per MW",
        f"{selected['capex_per_mw_million_eur']:.2f} M\u20ac/MW",
    )

st.divider()

# Row 2: Charts
chart_left, chart_right = st.columns(2)

# Left: Comparison bar chart
with chart_left:
    comparison_df = pd.DataFrame(result["comparison"])
    comparison_df = comparison_df.sort_values("lcoe_eur_mwh", ascending=True)
    comparison_df["color"] = comparison_df["project_name"].apply(
        lambda name: COLOR_HIGHLIGHT if name == selected["project_name"] else COLOR_PRIMARY
    )

    fig_comparison = px.bar(
        comparison_df,
        x="lcoe_eur_mwh",
        y="project_name",
        orientation="h",
        title="LCOE Comparison Across Projects",
        labels={"lcoe_eur_mwh": "LCOE (EUR/MWh)", "project_name": ""},
        color="color",
        color_discrete_map="identity",
    )
    fig_comparison.update_layout(
        showlegend=False,
        height=max(400, len(comparison_df) * 35),
        xaxis_title="LCOE (EUR/MWh)",
        margin=dict(l=10, r=10, t=40, b=10),
    )
    st.plotly_chart(fig_comparison, use_container_width=True)

# Right: Sensitivity line chart
with chart_right:
    sensitivity_df = pd.DataFrame(result["sensitivity"])
    sensitivity_df["rate_pct"] = sensitivity_df["parameter_value"] * 100

    fig_sensitivity = px.line(
        sensitivity_df,
        x="rate_pct",
        y="lcoe_eur_mwh",
        title="LCOE Sensitivity to Discount Rate",
        labels={
            "rate_pct": "Discount Rate (%)",
            "lcoe_eur_mwh": "LCOE (EUR/MWh)",
        },
        markers=True,
    )
    fig_sensitivity.update_traces(line_color=COLOR_SENSITIVITY)

    # Mark current discount rate
    fig_sensitivity.add_vline(
        x=discount_rate_pct,
        line_dash="dash",
        line_color=COLOR_MARKER,
        annotation_text=f"Selected: {discount_rate_pct:.1f}%",
        annotation_position="top right",
    )
    fig_sensitivity.update_layout(
        height=400,
        margin=dict(l=10, r=10, t=40, b=10),
    )
    st.plotly_chart(fig_sensitivity, use_container_width=True)

st.divider()

# Row 3: Project details table
st.subheader("Project Details")

table_rows = []
for proj in result["comparison"]:
    original = next(
        (p for p in projects if p["project_name"] == proj["project_name"]),
        None,
    )
    table_rows.append(
        {
            "Project Name": proj["project_name"],
            "Country": original["country"] if original else "",
            "Capacity (MW)": original["capacity_mw"] if original else 0,
            "LCOE (EUR/MWh)": proj["lcoe_eur_mwh"],
            "Total Cost (M\u20ac)": proj["total_lifetime_cost_million_eur"],
            "Total Energy (GWh)": proj["total_lifetime_energy_gwh"],
            "CAPEX/MW (M\u20ac)": proj["capex_per_mw_million_eur"],
            "Annual Energy (GWh)": proj["annual_energy_gwh"],
        }
    )

table_df = pd.DataFrame(table_rows)
st.dataframe(
    table_df,
    use_container_width=True,
    hide_index=True,
)
