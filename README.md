# Litestar Template

A starter template for the [Litestar](https://litestar.dev/) ASGI framework.

## Project structure

```
.
├── main.py                          # Dev server entrypoint
├── pyproject.toml
├── init.sql                         # Database initialization + sample data
├── src/
│   └── litestar_template/
│       ├── app.py                   # Application factory
│       ├── db.py                    # Database engine and session management
│       ├── models.py                # SQLAlchemy ORM models (PostGIS)
│       ├── services.py              # Database-backed service layer
│       └── controllers/
│           ├── health.py            # GET /health
│           ├── items.py             # /places CRUD controller (geospatial)
│           └── models.py            # Dataclass models
└── tests/
    └── test_app.py
```

## Setup

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
```

## Run

### Local

```powershell
python main.py
```

### Docker

```powershell
docker compose up --build
```

Then open http://127.0.0.1:8000/schema/swagger for interactive API docs.

## Test

```powershell
pytest
```

## Database

The template includes PostgreSQL 18 with PostGIS for geospatial data. The database is initialized with sample Norwegian cities on first run.

**Connection:** `postgresql+asyncpg://litestar:litestar@localhost:5432/litestar_template`

**Sample data:** Five Norwegian cities (Oslo, Bergen, Trondheim, Stavanger, Tromsø) with coordinates.

## Extend

- Add controllers under `src/litestar_template/controllers/` and register them in `create_app()`.
- Add database models in `models.py` and services in `services.py`.
- Use PostGIS spatial queries for geospatial operations (distance, bounding box, etc.).