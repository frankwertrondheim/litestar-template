import logging.config
import os
from pathlib import Path
from typing import Any

from litestar import Litestar
from litestar.config.cors import CORSConfig

from litestar_template.controllers.health import health_check, ready_check
from litestar_template.controllers.places import PlaceController
from litestar_template.db import dispose_engine

# Debug mode is on unless LITESTAR_ENV is set to production
DEBUG = os.environ.get("LITESTAR_ENV", "development") != "production"


async def on_shutdown() -> None:
    await dispose_engine()


def configure_logging() -> None:
    """Configure file-based logging with weekly rotation (see logging.ini)."""
    config_path = Path(__file__).resolve().parent.parent.parent / "logging.ini"
    if config_path.exists():
        # %(here)s resolves to the directory containing logging.ini.
        # Use forward slashes so the value is safe inside logging.ini's eval().
        logging.config.fileConfig(
            config_path, defaults={"here": str(config_path.parent).replace("\\", "/")}
        )


configure_logging()


def create_app(dependencies: dict[str, Any] | None = None) -> Litestar:
    """Application factory.

    ``dependencies`` allows overriding DI providers (used by tests to inject
    an isolated session).
    """
    return Litestar(
        logging_config=None,  # keep our fileConfig setup; don't let Litestar override it
        route_handlers=[health_check, ready_check, PlaceController],
        dependencies=dependencies,
        cors_config=CORSConfig(
            allow_origins=["*"],
            allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
            allow_headers=["*"],
        ),
        on_shutdown=[on_shutdown],
        debug=DEBUG,
    )


app = create_app()