# Building Report API

FastAPI backend for processing Saint Petersburg residential building data, estimating physical wear and generating building reports. Developed as a hackathon project.

## Features
- Search buildings by address, street, district or building series.
- Import and normalize municipal open data.
- Estimate building wear and redevelopment (KRT) risk using service-layer rules.
- Generate and persist summary reports; export saved reports as HTML and PDF.
- PostgreSQL persistence, schema migrations and OpenAPI documentation.

## Architecture

```mermaid
flowchart LR
 A[Municipal open API] --> B[Import and normalization]
 B --> C[(PostgreSQL)]
 D[API client] --> E[FastAPI routers]
 E --> F[Calculation and report services]
 F --> C
 F --> G[HTML and PDF reports]
```

**Stack:** Python · FastAPI · SQLAlchemy · PostgreSQL · Alembic · Pydantic · Jinja2 · ReportLab

## Local setup

Install Python and PostgreSQL, create a local database, and run from the repository root:

```bash
git clone https://github.com/choco-chopic/building-report-api.git
cd building-report-api
python -m venv .venv
```

Activate the environment for your platform and install dependencies:

```bash
python -m pip install -r requirements.txt
```

Create a local `.env` from `.env.example`. Add `DATABASE_URL` using your own PostgreSQL connection string (for example, `postgresql://USER:PASSWORD@localhost:5432/DB_NAME`). Keep credentials outside version control.

```bash
alembic upgrade head
python -m scripts.import_buildings_to_db
uvicorn app.main:app --reload
```

The import script limits the initial import to five pages by default. See `scripts/` for data synchronization, reference-data seeding and diagnostic utilities.

- Swagger UI: http://127.0.0.1:8000/docs
- Health check: http://127.0.0.1:8000/health

## API examples

| Method | Path | Purpose |
| --- | --- | --- |
| GET | /api/v1/buildings?query=... | Search buildings |
| GET | /api/v1/buildings/{external_id} | Building details |
| GET | /api/v1/buildings/{external_id}/wear | Wear estimate |
| GET | /api/v1/buildings/{external_id}/krt-risk | KRT risk estimate |
| GET | /api/v1/buildings/{external_id}/summary-report | Summary |
| POST | /api/v1/buildings/{external_id}/reports | Save report |
| GET | /api/v1/reports/{report_id}/html | HTML report |
| GET | /api/v1/reports/{report_id}/pdf | PDF report |

## Structure

- `app/api/` — endpoints and dependencies
- `app/services/` — import, calculation and reporting logic
- `app/models/`, `app/repositories/`, `app/schemas/` — persistence and API models
- `alembic/` — migrations
- `scripts/` — import and diagnostic utilities

## Limitations

Hackathon prototype, not a certified structural assessment or official redevelopment decision tool. Results depend on source data and calculation assumptions. Setup commands were reviewed against repository files but have not been executed during this documentation update.
