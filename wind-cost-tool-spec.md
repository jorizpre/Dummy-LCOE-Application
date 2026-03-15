# Project Specification: Offshore Wind Cost Estimation Tool (Dummy Version)

## Purpose of This Document

This is a complete specification for an LLM coding agent (Claude Code, Cursor, etc.) to build a **fully functional dummy version** of a back-office cost estimation tool. Every component uses mock data so the application can run locally on Windows without any external database or service.

The goal is a working prototype that demonstrates the full architecture end-to-end: user selects input → API processes request → calculations run → results and charts display in the browser.

---

## Architecture

```
[Browser] → [Streamlit UI :8501] → [FastAPI API :8000] → [SQLite local DB]
```

**Strict separation of concerns:**
- **Streamlit** (frontend): UI only. No business logic, no direct DB access. Calls FastAPI via HTTP.
- **FastAPI** (backend): API endpoints, database access, calculation logic.
- **SQLite** (database): Stands in for MSSQL. Used via SQLAlchemy so the switch to MSSQL later requires only a connection string change.

---

## Tech Stack

| Component       | Technology                     | Version Constraint   |
|-----------------|--------------------------------|----------------------|
| Language        | Python                         | 3.11+                |
| Frontend        | Streamlit                      | latest stable        |
| Backend API     | FastAPI + Uvicorn              | latest stable        |
| ORM / DB layer  | SQLAlchemy                     | 2.x                  |
| Database        | SQLite (file-based, local)     | built-in             |
| Charting        | Plotly Express                 | latest stable        |
| HTTP client     | requests                       | latest stable        |
| Data handling   | pandas                         | latest stable        |
| Env config      | python-dotenv                  | latest stable        |

---

## Folder Structure

```
wind-cost-tool/
├── backend/
│   ├── __init__.py
│   ├── logging_config.py        # Python logging setup
│   ├── main.py                  # FastAPI app, CORS config, endpoint definitions
│   ├── database.py              # SQLAlchemy engine, session management, DB init
│   ├── models.py                # Pydantic models (request/response schemas)
│   ├── seed_data.py             # Script to populate SQLite with dummy data
│   ├── queries.py               # Functions that query the database
│   └── calculations.py          # Pure business logic / calculations
├── frontend/
│   └── app.py                   # Streamlit application
├── .env                         # Environment variables (DB path, API URL) — gitignored
├── .env.example                 # Template for .env with default values
├── .gitignore                   # Python/DB/IDE exclusions
├── requirements.txt
├── run.bat                      # Windows batch file to start both services
└── README.md                    # How to set up and run
```

---

## Environment Variables (.env)

```
DATABASE_URL=sqlite:///./wind_cost.db
API_URL=http://localhost:8000
API_HOST=0.0.0.0
API_PORT=8000
STREAMLIT_PORT=8501
```

A `.env.example` file with the same content (and comments) is provided so new developers know what variables to set. The `.env` file itself is gitignored.

---

## requirements.txt

```
fastapi
uvicorn[standard]
sqlalchemy>=2.0
streamlit
plotly
pandas
requests
python-dotenv
```

---

## Database Schema & Dummy Data

### Table: `projects`

Represents offshore wind farm projects with known cost data.

| Column              | Type    | Description                                      |
|---------------------|---------|--------------------------------------------------|
| id                  | INTEGER | Primary key, autoincrement                       |
| project_name        | TEXT    | Name of the wind farm project                    |
| country             | TEXT    | Country where the project is located             |
| year_commissioned   | INTEGER | Year the project was commissioned                |
| capacity_mw         | REAL    | Installed capacity in megawatts                  |
| num_turbines        | INTEGER | Number of turbines                               |
| water_depth_m       | REAL    | Average water depth at site in meters            |
| distance_to_shore_km| REAL    | Distance from shore in kilometers                |
| capex_million_eur   | REAL    | Total capital expenditure in million EUR         |
| opex_million_eur_yr | REAL    | Annual operational expenditure in million EUR/yr |
| capacity_factor     | REAL    | Expected capacity factor (0.0 - 1.0)            |
| project_lifetime_yr | INTEGER | Expected operational lifetime in years           |

### Dummy Data (seed_data.py)

Populate with **15 realistic-looking dummy projects**. The complete seed data is defined below. Values are plausible and inspired by real European offshore wind farms, covering 7 countries (Denmark, Germany, UK, Netherlands, Belgium, France, Poland), years 2017–2025, capacities 309–1500 MW, water depths 12–40m, and distances 12–130km.

```python
SEED_PROJECTS = [
    {
        "project_name": "NorthSea Alpha",
        "country": "Denmark",
        "year_commissioned": 2020,
        "capacity_mw": 600.0,
        "num_turbines": 72,
        "water_depth_m": 18.5,
        "distance_to_shore_km": 32.0,
        "capex_million_eur": 1850.0,
        "opex_million_eur_yr": 62.0,
        "capacity_factor": 0.48,
        "project_lifetime_yr": 25,
    },
    {
        "project_name": "Baltic Breeze",
        "country": "Germany",
        "year_commissioned": 2019,
        "capacity_mw": 400.0,
        "num_turbines": 50,
        "water_depth_m": 28.0,
        "distance_to_shore_km": 55.0,
        "capex_million_eur": 1420.0,
        "opex_million_eur_yr": 48.0,
        "capacity_factor": 0.45,
        "project_lifetime_yr": 25,
    },
    {
        "project_name": "Thames Estuary Wind",
        "country": "United Kingdom",
        "year_commissioned": 2018,
        "capacity_mw": 1200.0,
        "num_turbines": 140,
        "water_depth_m": 15.0,
        "distance_to_shore_km": 20.0,
        "capex_million_eur": 3200.0,
        "opex_million_eur_yr": 105.0,
        "capacity_factor": 0.42,
        "project_lifetime_yr": 25,
    },
    {
        "project_name": "Dogger Bank East",
        "country": "United Kingdom",
        "year_commissioned": 2024,
        "capacity_mw": 1400.0,
        "num_turbines": 95,
        "water_depth_m": 22.0,
        "distance_to_shore_km": 130.0,
        "capex_million_eur": 4100.0,
        "opex_million_eur_yr": 120.0,
        "capacity_factor": 0.55,
        "project_lifetime_yr": 30,
    },
    {
        "project_name": "Borssele Cluster",
        "country": "Netherlands",
        "year_commissioned": 2021,
        "capacity_mw": 752.0,
        "num_turbines": 77,
        "water_depth_m": 16.0,
        "distance_to_shore_km": 22.0,
        "capex_million_eur": 2050.0,
        "opex_million_eur_yr": 68.0,
        "capacity_factor": 0.49,
        "project_lifetime_yr": 25,
    },
    {
        "project_name": "Norther Wind Park",
        "country": "Belgium",
        "year_commissioned": 2019,
        "capacity_mw": 370.0,
        "num_turbines": 44,
        "water_depth_m": 20.0,
        "distance_to_shore_km": 23.0,
        "capex_million_eur": 1200.0,
        "opex_million_eur_yr": 40.0,
        "capacity_factor": 0.43,
        "project_lifetime_yr": 25,
    },
    {
        "project_name": "Saint-Nazaire Offshore",
        "country": "France",
        "year_commissioned": 2022,
        "capacity_mw": 480.0,
        "num_turbines": 80,
        "water_depth_m": 12.0,
        "distance_to_shore_km": 12.0,
        "capex_million_eur": 1800.0,
        "opex_million_eur_yr": 55.0,
        "capacity_factor": 0.40,
        "project_lifetime_yr": 25,
    },
    {
        "project_name": "Baltic Power",
        "country": "Poland",
        "year_commissioned": 2025,
        "capacity_mw": 1200.0,
        "num_turbines": 76,
        "water_depth_m": 25.0,
        "distance_to_shore_km": 23.0,
        "capex_million_eur": 4200.0,
        "opex_million_eur_yr": 95.0,
        "capacity_factor": 0.44,
        "project_lifetime_yr": 30,
    },
    {
        "project_name": "Gemini Wind Farm",
        "country": "Netherlands",
        "year_commissioned": 2017,
        "capacity_mw": 600.0,
        "num_turbines": 150,
        "water_depth_m": 30.0,
        "distance_to_shore_km": 85.0,
        "capex_million_eur": 2800.0,
        "opex_million_eur_yr": 85.0,
        "capacity_factor": 0.46,
        "project_lifetime_yr": 25,
    },
    {
        "project_name": "Kriegers Flak",
        "country": "Denmark",
        "year_commissioned": 2021,
        "capacity_mw": 604.0,
        "num_turbines": 72,
        "water_depth_m": 18.0,
        "distance_to_shore_km": 15.0,
        "capex_million_eur": 1650.0,
        "opex_million_eur_yr": 52.0,
        "capacity_factor": 0.50,
        "project_lifetime_yr": 25,
    },
    {
        "project_name": "Hornsea Two",
        "country": "United Kingdom",
        "year_commissioned": 2022,
        "capacity_mw": 1386.0,
        "num_turbines": 165,
        "water_depth_m": 35.0,
        "distance_to_shore_km": 89.0,
        "capex_million_eur": 3800.0,
        "opex_million_eur_yr": 115.0,
        "capacity_factor": 0.52,
        "project_lifetime_yr": 25,
    },
    {
        "project_name": "Wikinger Offshore",
        "country": "Germany",
        "year_commissioned": 2018,
        "capacity_mw": 350.0,
        "num_turbines": 70,
        "water_depth_m": 40.0,
        "distance_to_shore_km": 75.0,
        "capex_million_eur": 1350.0,
        "opex_million_eur_yr": 42.0,
        "capacity_factor": 0.44,
        "project_lifetime_yr": 25,
    },
    {
        "project_name": "Fecamp Offshore",
        "country": "France",
        "year_commissioned": 2023,
        "capacity_mw": 497.0,
        "num_turbines": 71,
        "water_depth_m": 25.0,
        "distance_to_shore_km": 13.0,
        "capex_million_eur": 2000.0,
        "opex_million_eur_yr": 58.0,
        "capacity_factor": 0.41,
        "project_lifetime_yr": 25,
    },
    {
        "project_name": "Rentel Wind Farm",
        "country": "Belgium",
        "year_commissioned": 2018,
        "capacity_mw": 309.0,
        "num_turbines": 42,
        "water_depth_m": 22.0,
        "distance_to_shore_km": 32.0,
        "capex_million_eur": 1100.0,
        "opex_million_eur_yr": 35.0,
        "capacity_factor": 0.42,
        "project_lifetime_yr": 25,
    },
    {
        "project_name": "Hollandse Kust Zuid",
        "country": "Netherlands",
        "year_commissioned": 2023,
        "capacity_mw": 1500.0,
        "num_turbines": 139,
        "water_depth_m": 18.0,
        "distance_to_shore_km": 18.5,
        "capex_million_eur": 3500.0,
        "opex_million_eur_yr": 110.0,
        "capacity_factor": 0.51,
        "project_lifetime_yr": 30,
    },
]
```

**Important:** The seed script should:
1. Create the SQLite database file if it doesn't exist.
2. Create the `projects` table if it doesn't exist.
3. Only insert seed data if the table is empty (to avoid duplicates on re-run).
4. Log confirmation of how many rows were inserted (use `logging`, not `print`).

The seed script should also be called automatically when the FastAPI app starts (in `main.py` on startup), so the user never needs to run it manually.

---

## Backend Implementation Details

### logging_config.py

Configure standard Python logging for the backend. Use `logging.basicConfig` with format `"%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"` and output to stdout. Provide a `setup_logging()` function that is called once at app startup. All backend modules should use `logging.getLogger(__name__)` instead of `print()`.

### database.py

- Create SQLAlchemy engine from `DATABASE_URL` env var.
- **Windows path handling:** Resolve the SQLite path to an absolute path using `pathlib.Path.resolve()` before creating the engine. This handles OneDrive paths, spaces, and relative path issues.
- Define a `get_db()` dependency that yields a session and closes it after the request.
- Define the `projects` table using SQLAlchemy's `Table` + `MetaData` approach (not the ORM class-mapping approach — keep it simple).
- Include an `init_db()` function that creates tables and seeds data.

### models.py — Pydantic Schemas

Define these models with **validation constraints** using `Field()`:

```python
from pydantic import BaseModel, Field

class ProjectSummary(BaseModel):
    """For populating the dropdown — minimal info."""
    id: int
    project_name: str
    country: str
    capacity_mw: float

class ProjectDetail(BaseModel):
    """Full project data."""
    # All columns from the projects table

class CalculationRequest(BaseModel):
    """What the user sends to trigger a calculation."""
    project_id: int = Field(..., gt=0, description="ID of the project to calculate")
    discount_rate: float = Field(
        ..., ge=0.01, le=0.30,
        description="Discount rate as a decimal (e.g., 0.08 for 8%)"
    )
    electricity_price_eur_mwh: float = Field(
        ..., ge=0.0, le=500.0,
        description="Electricity price in EUR/MWh (placeholder for future revenue analysis)"
    )

class LCOEResult(BaseModel):
    """Levelized Cost of Energy calculation result."""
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
    """Full response to the user."""
    selected_project: LCOEResult
    comparison: list[LCOEResult]  # Same calc for all projects
    sensitivity: list[SensitivityPoint]  # Sensitivity on discount rate
```

**Note:** The `electricity_price_eur_mwh` field is accepted in the request but is not used in the current LCOE calculation. It is included as a placeholder for future revenue analysis features. The field is validated to ensure it falls within a reasonable range.

### calculations.py — Business Logic

Implement these **pure functions** (no DB access, no side effects — they take data in and return results):

**1. LCOE Calculation (Levelized Cost of Energy)**

```
LCOE = Total Lifetime Cost / Total Lifetime Energy

Where:
  Total Lifetime Cost = CAPEX + sum over years of (OPEX / (1 + discount_rate)^year)
  Total Lifetime Energy = sum over years of (Annual Energy / (1 + discount_rate)^year)
  Annual Energy (MWh) = capacity_mw * capacity_factor * 8760
```

This is a simplified but real LCOE formula using discounted cash flows. The result (LCOE in EUR/MWh) is computed as: `Total Lifetime Cost (in EUR) / Total Lifetime Energy (in MWh)`. Convert million EUR to EUR by multiplying by 1e6 before dividing.

**2. Sensitivity Analysis**

Run the LCOE calculation for the selected project across a range of discount rates:
- From 4% to 12% in 0.5% increments (i.e., 0.04, 0.045, 0.05, ..., 0.12)
- Return a list of `SensitivityPoint` dicts with `parameter_name="discount_rate"`, `parameter_value` as the decimal rate, and `lcoe_eur_mwh` as the result

**3. Comparison**

Run the LCOE calculation for all projects using the user's selected discount rate and electricity price.

### queries.py — Database Access

Use **SQLAlchemy Core `select()` statements** (not raw `text()` SQL). This provides column-level type safety, automatic parameter binding, and makes the future MSSQL migration trivial since SQLAlchemy generates dialect-specific SQL.

Implement:
- `get_all_projects_summary(db) → list[dict]` — for populating the dropdown.
- `get_project_by_id(db, project_id) → dict | None` — fetch one project's full data. Returns `None` if not found.
- `get_all_projects(db) → list[dict]` — fetch all projects for comparison.

Query functions return plain dicts. Conversion to Pydantic models happens at the endpoint level.

### main.py — FastAPI Endpoints

```
GET  /projects              → list[ProjectSummary]     # Dropdown data
GET  /projects/{project_id} → ProjectDetail            # Single project details
POST /calculate             → CalculationResponse      # Main calculation
GET  /health                → {"status": "ok"}         # Health check
```

**CORS:** Enable CORS middleware to allow requests from `localhost:8501` (Streamlit's default port).

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Fine for local dev
    allow_methods=["*"],
    allow_headers=["*"],
)
```

**Startup event:** Call `setup_logging()` and `init_db()` on app startup to ensure logging is configured and the database and seed data exist.

**Error handling:** Use `HTTPException` for known error conditions:

| Scenario | HTTP Status | Behavior |
|----------|-------------|----------|
| `GET /projects/{id}` with non-existent id | 404 | `HTTPException(404, "Project with id {id} not found")` |
| `POST /calculate` with non-existent project_id | 404 | `HTTPException(404, "Project with id {id} not found")` |
| Invalid `discount_rate` or `electricity_price` | 422 | Handled automatically by Pydantic `Field()` validators |
| Unexpected calculation error | 500 | Catch exception, log it, return `HTTPException(500, "Calculation error")` |

---

## Frontend Implementation Details

### app.py — Streamlit Application

The UI should have this layout and flow:

#### Page Configuration
- Page title: "Wind Farm Cost Estimator"
- Page icon: 🌊 (or similar)
- Layout: "wide"

#### Session State

Define these session state keys, initialized on first load:

| Key | Type | Default | Purpose |
|-----|------|---------|---------|
| `calculation_result` | `dict \| None` | `None` | Full CalculationResponse from the API |
| `selected_project_id` | `int \| None` | `None` | Currently selected project's ID |

On first load (before any calculation), the main area displays an `st.info()` message prompting the user to select a project and click "Run Calculation".

#### Centralized API Helper

Implement a `call_api()` function that wraps all HTTP calls with error handling:

```python
def call_api(method: str, endpoint: str, **kwargs) -> dict | None:
    """Centralized API caller with error handling."""
    try:
        response = requests.get/post(url, timeout=10/30)
        response.raise_for_status()
        return response.json()
    except requests.ConnectionError:
        st.error(f"Cannot connect to the API at {API_URL}. Is the backend running?")
        return None
    except requests.Timeout:
        st.error("The API request timed out. Please try again.")
        return None
    except requests.HTTPError as e:
        if e.response.status_code == 404:
            st.error("The requested project was not found.")
        elif e.response.status_code == 422:
            st.error("Invalid input parameters. Please check your values.")
        else:
            st.error(f"API error: {e.response.status_code}")
        return None
```

#### Sidebar: Input Controls
1. **Project selector**: `st.selectbox` populated from `GET /projects`. Display as "ProjectName (Country, Capacity MW)".
2. **Discount rate**: `st.slider` from 4.0% to 12.0%, default 8.0%, step 0.5%.
3. **Electricity price**: `st.number_input` in EUR/MWh, default 55.0, min 20.0, max 150.0, step 5.0.
4. **Calculate button**: `st.button("Run Calculation", type="primary", use_container_width=True)`.

If the backend is unreachable and the project list is empty, show `st.sidebar.warning("No projects loaded. Is the backend running?")` and stop execution with `st.stop()`.

#### Loading State

Wrap the calculation API call in `st.spinner("Running LCOE calculations...")` so the user sees a loading indicator while waiting. Streamlit naturally disables widgets during re-runs, preventing double-clicks.

#### Project List Caching

Cache the `GET /projects` call using `@st.cache_data(ttl=300)`. Do NOT cache the calculation — it depends on user inputs.

#### Main Area: Results (shown after calculation)

Use `st.session_state` to store results so they persist across Streamlit re-runs.

**Row 1 — Key Metrics (4 columns using `st.columns`):**
- LCOE (EUR/MWh) — `st.metric`
- Total Lifetime Cost (M€) — `st.metric`
- Total Lifetime Energy (GWh) — `st.metric`
- CAPEX per MW (M€/MW) — `st.metric`

**Row 2 — Two charts side by side (`st.columns(2)`):**

Left: **Project Comparison Bar Chart**
- Plotly horizontal bar chart
- All projects on y-axis, LCOE on x-axis
- Highlight the selected project in orange (`#ff7f0e`), all others in steel blue (`#1f77b4`)
- Sort by LCOE ascending
- Title: "LCOE Comparison Across Projects"
- Scale chart height to number of projects: `height=max(400, len(projects) * 35)`

Right: **Sensitivity Analysis Line Chart**
- Plotly line chart with markers
- X-axis: discount rate (displayed as %, e.g., "4.0", "4.5", ..., "12.0")
- Y-axis: LCOE (EUR/MWh)
- Line color: green (`#2ca02c`)
- Mark the user's selected discount rate with a vertical dashed red line (`#d62728`) and annotation
- Title: "LCOE Sensitivity to Discount Rate"

**Chart color constants** (define at module level):
```python
COLOR_PRIMARY = "#1f77b4"       # Steel blue — default bar color
COLOR_HIGHLIGHT = "#ff7f0e"     # Orange — selected project
COLOR_SENSITIVITY = "#2ca02c"   # Green — sensitivity line
COLOR_MARKER = "#d62728"        # Red — current discount rate marker
```

**Row 3 — Full width:**

**Project Details Table**
- `st.dataframe` showing all projects with their calculated LCOE
- Sortable by clicking column headers (Streamlit's default behavior)
- Include columns: Project Name, Country, Year, Capacity (MW), Water Depth (m), Distance to Shore (km), CAPEX (M€), LCOE (EUR/MWh)

---

## run.bat — Windows Startup Script

Create a batch file that starts both services in separate processes:

```bat
@echo off
cd /d "%~dp0"
echo Starting Wind Cost Estimator...
echo.

REM Activate virtual environment if it exists
if exist .venv\Scripts\activate.bat (
    call .venv\Scripts\activate.bat
)

echo Starting FastAPI backend...
start "FastAPI Backend" cmd /k "uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload"

REM Wait a few seconds for the backend to start
timeout /t 3 /nobreak > nul

echo Starting Streamlit frontend...
start "Streamlit Frontend" cmd /k "streamlit run frontend/app.py --server.port 8501"

echo.
echo Both services are starting.
echo  - Backend API:  http://localhost:8000/docs
echo  - Frontend UI:  http://localhost:8501
echo.
echo Close both command windows to stop the services.
```

---

## README.md Content

The README should contain:

1. **What this is**: One-paragraph description.
2. **Prerequisites**: Python 3.11+, pip.
3. **Setup instructions**:
   ```
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   ```
4. **How to run**: Double-click `run.bat` or run the two commands manually.
5. **How to access**: Links to `localhost:8501` (UI) and `localhost:8000/docs` (API docs).
6. **Project structure**: Brief explanation of what each file does.

---

## Implementation Order

Build in this exact sequence. **Verify each step works before moving to the next.**

### Step 1: Project scaffold
- Create folder structure, `requirements.txt`, `.env`, `.env.example`, `.gitignore`.
- Create virtual environment and install dependencies.
- ✅ Verify: `pip list` shows all packages.

### Step 2: Logging configuration
- Implement `backend/logging_config.py` with `setup_logging()`.
- ✅ Verify: Import and call without error.

### Step 3: Database layer
- Implement `database.py` (engine with Windows path fix, session, table definition).
- Implement `seed_data.py` with all 15 dummy projects.
- Implement `init_db()` that creates tables and seeds.
- ✅ Verify: Run `python -c "from backend.database import init_db; init_db()"` — SQLite file appears with 15 rows.

### Step 4: Pydantic models
- Implement all models in `models.py` with `Field()` validators on `CalculationRequest`.
- ✅ Verify: Models can be instantiated with sample data without validation errors.

### Step 5: Queries
- Implement all functions in `queries.py` using SQLAlchemy Core `select()`.
- ✅ Verify: Write a small test script that calls each query function and prints results.

### Step 6: Calculations
- Implement all functions in `calculations.py`.
- ✅ Verify: Call the LCOE function with hardcoded values, check the result makes sense (typical offshore wind LCOE is 40-120 EUR/MWh).

### Step 7: FastAPI app
- Implement `main.py` with all endpoints, CORS, startup event, and error handling.
- ✅ Verify: Run `uvicorn backend.main:app --reload`, open `http://localhost:8000/docs`, test each endpoint in Swagger UI.

### Step 8: Streamlit app
- Implement `app.py` with sidebar, session state, centralized API helper, metrics, charts (with color constants), and table.
- ✅ Verify: Run Streamlit, select a project, click Calculate, see metrics and charts.

### Step 9: Polish
- Create `run.bat` with `cd /d "%~dp0"` and venv activation.
- Write `README.md`.
- ✅ Verify: Follow README from scratch, everything works.

### Step 10: Integration test
- Test error scenarios: backend down, invalid project ID, extreme discount rates.
- Verify chart colors and highlighting.
- Verify session state persistence across Streamlit reruns.
- Sanity-check LCOE values for all 15 projects (should be 40-120 EUR/MWh).
- ✅ Verify: Full end-to-end run with multiple calculations.

---

## Quality Expectations

- **No commented-out code.** If it's not needed, don't include it.
- **Docstrings** on all functions (one-liner is fine for simple functions).
- **Type hints** on all function signatures.
- **Consistent formatting** — use standard Python conventions (PEP 8).
- **Meaningful variable names** — `discount_rate`, not `dr`. `annual_energy_mwh`, not `ae`.
- **No print statements for debugging** — use `logging.getLogger(__name__)` in all backend modules.
- **The app must look reasonable** — use Streamlit's layout features (columns, containers, dividers) to make it clean, not just a wall of widgets.

---

## What NOT To Build

- No authentication or login.
- No user management.
- No Docker or containerization.
- No CI/CD.
- No async endpoints (use sync `def`, FastAPI handles threading).
- No SQLAlchemy ORM models (use Core `Table` + `select()` queries).
- No database migrations (Alembic, etc.).
- No testing framework (yet).
- No multi-page Streamlit app — single page is fine.
- No custom Streamlit components.
- No deployment configuration.
