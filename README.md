# Litestar Template

A starter template for the [Litestar](https://litestar.dev/) ASGI framework.

## Project structure

```
.
├── main.py                          # Dev server entrypoint
├── pyproject.toml
├── src/
│   └── litestar_template/
│       ├── app.py                   # Application factory
│       ├── services.py              # Business logic + DI providers
│       └── controllers/
│           ├── health.py            # GET /health
│           ├── items.py             # /items CRUD controller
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

## Extend

- Add controllers under `src/litestar_template/controllers/` and register them in `create_app()`.
- Add dependencies/providers in `services.py`.
- Swap the in-memory `ItemService` for a database (Litestar has first-class SQLAlchemy support).