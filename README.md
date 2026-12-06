# Litestar Template

A starter template for the [Litestar](https://litestar.dev/) ASGI framework.

## Project structure

```
.
├── main.py                          # Dev server entrypoint
├── pyproject.toml
├── alembic.ini                      # Alembic migration config
├── migrations/                      # Alembic migrations (async env.py)
├── init.sql                         # Database bootstrap + sample data (fresh volumes)
├── src/
│   └── litestar_template/
│       ├── app.py                   # Application factory
│       ├── db.py                    # Database engine and session management
│       ├── models.py                # SQLAlchemy ORM models (PostGIS)
│       ├── schemas.py               # Request/response DTOs
│       ├── services.py              # Database-backed service layer
│       ├── json_formatter.py        # JSON log formatter (LOG_FORMAT=json)
│       └── controllers/
│           ├── health.py            # GET /health (liveness), GET /ready (DB check)
│           └── places.py            # /places CRUD controller (geospatial)
└── tests/
    ├── conftest.py                  # Isolated session fixture (transaction rollback)
    └── test_app.py
```

## Run

Everything runs in Docker (via WSL on Windows) — no local Python environment needed.

```powershell
docker compose up --build -d
```

Then open http://127.0.0.1:8000/schema/swagger for interactive API docs.

## Test

Tests run inside a container against the PostGIS database:

```powershell
docker compose run --rm test
```

## API endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Liveness probe (process is up) |
| GET | `/ready` | Readiness probe (verifies DB connection, 503 if down) |
| GET | `/places` | List all places |
| GET | `/places/{place_id}` | Get one place |
| GET | `/places/nearby` | Find places within a radius (query: `longitude`, `latitude`, `radius_km`, `limit`) |
| POST | `/places` | Create a place |
| DELETE | `/places/{place_id}` | Delete a place |

Example:

```
GET /places/nearby?longitude=10.75&latitude=59.91&radius_km=100
```

Returns places sorted by distance with a `distance_km` field.

## Database

The template includes PostgreSQL 18 with PostGIS for geospatial data. The database is initialized with sample Norwegian cities on first run.

### Migrations

Schema changes are managed with [Alembic](https://alembic.sqlalchemy.org/). Migrations run automatically (`alembic upgrade head`) before the API and tests start in Docker Compose.

```powershell
# Create a new migration from model changes
docker compose run --rm api alembic revision --autogenerate -m "describe change"

# Apply pending migrations
docker compose run --rm api alembic upgrade head

# Roll back one revision
docker compose run --rm api alembic downgrade -1
```

`init.sql` still bootstraps a fresh volume (extension, table, index, sample data); the initial migration `0001_initial` mirrors it so migrations are the source of truth for schema evolution.

**Connection:** `postgresql+asyncpg://litestar:litestar@localhost:5432/litestar_template`

**Sample data:** Five Norwegian cities (Oslo, Bergen, Trondheim, Stavanger, Tromsø) with coordinates.

## Configuration

Environment variables:

| Variable | Default | Description |
|----------|---------|-------------|
| `DATABASE_URL` | `postgresql+asyncpg://litestar:litestar@localhost:5432/litestar_template` | Database connection |
| `LITESTAR_ENV` | `development` | Set to `production` to disable debug mode |
| `RATE_LIMIT` | `120/minute` | Rate limit as `<count>/<duration>`; set to `0` to disable |
| `LOG_FORMAT` | `default` | Set to `json` for one JSON object per log line |

Rate-limited requests get `RateLimit-*` response headers; exceeding the limit returns `429`.

## Development tooling

- **CI** (`.github/workflows/ci.yml`): runs ruff and the test suite against a PostGIS service container on every push/PR.
- **Pre-commit** (`.pre-commit-config.yaml`): ruff lint + format. Install once with `pip install pre-commit && pre-commit install`.

## Extend

- Add controllers under `src/litestar_template/controllers/` and register them in `create_app()`.
- Add database models in `models.py`, DTOs in `schemas.py`, and services in `services.py`.
- Use PostGIS spatial queries for geospatial operations (distance, bounding box, etc.).