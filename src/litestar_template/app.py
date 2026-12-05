from litestar import Litestar
from litestar.config.cors import CORSConfig

from litestar_template.controllers.health import health_check
from litestar_template.controllers.items import PlaceController
from litestar_template.db import dispose_engine


async def on_shutdown() -> None:
    await dispose_engine()


def create_app() -> Litestar:
    """Application factory."""
    return Litestar(
        route_handlers=[health_check, PlaceController],
        cors_config=CORSConfig(
            allow_origins=["*"],
            allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
            allow_headers=["*"],
        ),
        on_shutdown=[on_shutdown],
        debug=True,
    )


app = create_app()