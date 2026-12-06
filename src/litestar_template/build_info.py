"""Build metadata baked into the Docker image at build time.

The values are injected via --build-arg in the Dockerfile and surfaced in the
OpenAPI schema (and thus Swagger UI / ReDoc) so it's easy to tell how current
a running API instance is.
"""

import os
from datetime import datetime
from zoneinfo import ZoneInfo

# Norwegian local time (CET/CEST with automatic DST handling).
LOCAL_TZ = ZoneInfo("Europe/Oslo")

# Fallbacks for local (non-Docker) runs.
BUILD_TIME = os.environ.get("BUILD_TIME", "unknown")
BUILD_SHA = os.environ.get("BUILD_SHA", "unknown")


def build_time_iso() -> str | None:
    """Return the image build time in Norwegian local time, or None if unknown."""
    if BUILD_TIME == "unknown":
        return None
    try:
        return datetime.fromtimestamp(int(BUILD_TIME), tz=LOCAL_TZ).isoformat()
    except ValueError:
        return None


def build_info() -> dict[str, str]:
    """Return build metadata for the OpenAPI info block."""
    info = {"build_time": BUILD_TIME}
    if BUILD_SHA != "unknown":
        info["build_sha"] = BUILD_SHA
    return info