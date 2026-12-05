from typing import Annotated

from litestar import Controller, delete, get, post
from litestar.di import Provide
from litestar.params import Dependency, PathParameter
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from litestar_template.db import get_session
from litestar_template.services import PlaceService

from .models import PlaceCreate, PlaceResponse


def _to_response(p) -> PlaceResponse:
    # Use the WKT string attached by the service
    wkt = p._wkt
    # Parse "POINT(lon lat)" format
    coords = wkt.replace("POINT(", "").replace(")", "").split()
    lon, lat = float(coords[0]), float(coords[1])
    return PlaceResponse(
        id=p.id,
        name=p.name,
        description=p.description,
        longitude=lon,
        latitude=lat,
    )


class PlaceController(Controller):
    path = "/places"
    dependencies = {"session": Provide(get_session)}

    @get()
    async def list_places(
        self, session: Annotated[AsyncSession, Dependency]
    ) -> list[PlaceResponse]:
        service = PlaceService(session)
        places = await service.list()
        return [_to_response(p) for p in places]

    @get("/{place_id:int}")
    async def get_place(
        self,
        place_id: Annotated[int, PathParameter(description="Place ID")],
        session: Annotated[AsyncSession, Dependency],
    ) -> PlaceResponse:
        service = PlaceService(session)
        p = await service.get(place_id)
        return _to_response(p)

    @post(status_code=201)
    async def create_place(
        self,
        data: PlaceCreate,
        session: Annotated[AsyncSession, Dependency],
    ) -> PlaceResponse:
        service = PlaceService(session)
        p = await service.create(data.name, data.description, data.longitude, data.latitude)
        return _to_response(p)

    @delete("/{place_id:int}", status_code=204)
    async def delete_place(
        self,
        place_id: Annotated[int, PathParameter(description="Place ID")],
        session: Annotated[AsyncSession, Dependency],
    ) -> None:
        service = PlaceService(session)
        await service.delete(place_id)