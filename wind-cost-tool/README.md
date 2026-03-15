# Wind Farm Cost Estimator

A dummy prototype of a back-office cost estimation tool for offshore wind farm projects. It calculates the Levelized Cost of Energy (LCOE) using discounted cash flow analysis, compares projects, and shows sensitivity to discount rate changes. Built with Streamlit (frontend), FastAPI (backend), and SQLite (database).

## Prerequisites

- Python 3.11 or higher
- pip

## Setup

```bash
cd wind-cost-tool
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## How to Run

**Option 1: Double-click `run.bat`** (starts both services automatically).

**Option 2: Run manually** in two separate terminals:

```bash
# Terminal 1: Backend
uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload

# Terminal 2: Frontend
streamlit run frontend/app.py --server.port 8501
```

## How to Access

- **Frontend UI:** [http://localhost:8501](http://localhost:8501)
- **API Docs (Swagger):** [http://localhost:8000/docs](http://localhost:8000/docs)

## Project Structure

```
wind-cost-tool/
├── backend/
│   ├── __init__.py              # Package marker
│   ├── logging_config.py        # Python logging setup
│   ├── main.py                  # FastAPI app, endpoints, CORS
│   ├── database.py              # SQLAlchemy engine, table definition, DB init
│   ├── models.py                # Pydantic request/response schemas
│   ├── seed_data.py             # 15 dummy wind farm projects
│   ├── queries.py               # Database query functions
│   └── calculations.py          # LCOE calculation, sensitivity, comparison
├── frontend/
│   └── app.py                   # Streamlit UI
├── .env                         # Environment variables (local config)
├── .env.example                 # Template for .env
├── .gitignore                   # Git exclusions
├── requirements.txt             # Python dependencies
├── run.bat                      # Windows startup script
└── README.md                    # This file
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Health check |
| GET | `/projects` | List all projects (summary) |
| GET | `/projects/{id}` | Get full project details |
| POST | `/calculate` | Run LCOE calculation |
