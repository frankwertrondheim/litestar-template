import logging.config
import os
from pathlib import Path
from typing import Any

from litestar import Litestar
from litestar.config.cors import CORSConfig
from litestar.middleware import DefineMiddleware
from litestar.middleware.rate_limit import RateLimitConfig, RateLimitMiddleware
from litestar.openapi import OpenAPIConfig
from litestar.openapi.spec import Tag

from litestar_template.build_info import build_info, build_time_iso

# Redoc >= 3 ships an ES module that no longer exposes the global `Redoc`
# object, so Litestar's default "latest" redoc bundle renders a blank page.
# Pin the last UMD version (2.x), which still defines window.Redoc.
REDOC_JS_URL = "https://cdn.jsdelivr.net/npm/redoc@2/bundles/redoc.standalone.js"
from litestar_template.controllers.areas import AreaController
from litestar_template.controllers.health import health_check, ready_check
from litestar_template.controllers.ogc import OGCController
from litestar_template.controllers.places import PlaceController
from litestar_template.docs_plugins import MapRedocRenderPlugin, MapSwaggerRenderPlugin
from litestar_template.map_view import map_view
from litestar_template.db import dispose_engine

# Debug mode is on unless LITESTAR_ENV is set to production
DEBUG = os.environ.get("LITESTAR_ENV", "development") != "production"

# Rate limiting: "<count> per <duration>" (e.g. "100/minute"). Set to 0 to disable.
RATE_LIMIT = os.environ.get("RATE_LIMIT", "120/minute")


def build_rate_limit_middleware() -> DefineMiddleware | None:
    """Parse the RATE_LIMIT env var into a rate-limit middleware, or None to disable."""
    count, _, unit = RATE_LIMIT.partition("/")
    if not count.isdigit() or int(count) == 0:
        return None
    config = RateLimitConfig(rate_limit=(unit or "minute", int(count)))
    return DefineMiddleware(RateLimitMiddleware, config=config)


async def on_shutdown() -> None:
    await dispose_engine()


def configure_logging() -> None:
    """Configure file-based logging with weekly rotation (see logging.ini).

    Set LOG_FORMAT=json for one JSON object per line (production/aggregators).
    """
    config_path = Path(__file__).resolve().parent.parent.parent / "logging.ini"
    if config_path.exists():
        # %(here)s resolves to the directory containing logging.ini.
        # Use forward slashes so the value is safe inside logging.ini's eval().
        logging.config.fileConfig(
            config_path, defaults={"here": str(config_path.parent).replace("\\", "/")}
        )
        if os.environ.get("LOG_FORMAT") == "json":
            # Swap the file handler's formatter for the JSON one.
            from litestar_template.json_formatter import JsonFormatter

            for handler in logging.getLogger().handlers:
                handler.setFormatter(JsonFormatter())


configure_logging()


def create_app(dependencies: dict[str, Any] | None = None) -> Litestar:
    """Application factory.

    ``dependencies`` allows overriding DI providers (used by tests to inject
    an isolated session).
    """
    return Litestar(
        logging_config=None,  # keep our fileConfig setup; don't let Litestar override it
        route_handlers=[
            health_check,
            ready_check,
            PlaceController,
            AreaController,
            OGCController,
            map_view,
        ],
        dependencies=dependencies,
        cors_config=CORSConfig(
            allow_origins=["*"],
            allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
            allow_headers=["*"],
        ),
        openapi_config=OpenAPIConfig(
            title="Litestar Template API",
            version="0.1.0",
            description=(
                "A PostGIS-backed places API built with Litestar.\n\n"
                "**Image build time (Europe/Oslo):** "
                f"{build_time_iso() or 'unknown (non-Docker run)'}\n\n"
                "**Image git commit:** "
                f"`{build_info()['build_sha']}`"
            ),
            render_plugins=[
                MapSwaggerRenderPlugin(),
                MapRedocRenderPlugin(js_url=REDOC_JS_URL),
            ],
            tags=[
                Tag(name="health", description="Liveness and readiness probes"),
                Tag(name="places", description="CRUD and geo queries for places"),
                Tag(
                    name="areas",
                    description=(
                        "Polygon areas with varied geometry types "
                        "(Polygon, MultiPolygon, GeometryCollection)"
                    ),
                ),
                Tag(
                    name="ogc",
                    description=(
                        "OGC API - Features endpoints (GeoJSON) for the places collection"
                    ),
                ),
            ],
        ),
        on_shutdown=[on_shutdown],
        middleware=[build_rate_limit_middleware()] if build_rate_limit_middleware() else [],
        debug=DEBUG,
    )


app = create_app()
