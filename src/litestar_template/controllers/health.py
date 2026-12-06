from litestar import get
from litestar.exceptions import ServiceUnavailableException
from sqlalchemy import text

from litestar_template.db import get_session_factory


@get("/health", tags=["health"])
async def health_check() -> dict[str, str]:
    """Liveness probe: the process is up, no external dependencies checked."""
    return {"status": "ok"}


@get("/ready", tags=["health"])
async def ready_check() -> dict[str, str]:
    """Readiness probe: verifies the database connection with a trivial query."""
    try:
        async with get_session_factory()() as session:
            await session.execute(text("SELECT 1"))
    except Exception as exc:
        raise ServiceUnavailableException("Database is not available") from exc
    return {"status": "ready"}
