from litestar import Litestar
from litestar.config.cors import CORSConfig

from litestar_template.controllers.health import health_check
from litestar_template.controllers.items import ItemController


def create_app() -> Litestar:
    """Application factory."""
    return Litestar(
        route_handlers=[health_check, ItemController],
        cors_config=CORSConfig(
            allow_origins=["*"],
            allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
            allow_headers=["*"],
        ),
        debug=True,
    )


app = create_app()