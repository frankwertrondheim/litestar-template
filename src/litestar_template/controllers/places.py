from typing import Annotated

from litestar import Controller, delete, get, post
from litestar.di import Provide
from litestar.params import Body, Dependency, PathParameter, QueryParameter
from sqlalchemy.ext.asyncio import AsyncSession

from litestar_template.db import get_session
from litestar_template.schemas import NearbyPlace, PlaceCreate, PlaceResponse
from litestar_template.services import PlaceService


class PlaceController(Controller):
    path = "/places"
    tags = ["places"]
    dependencies = {"session": Provide(get_session)}

    @get()
    async def list_places(
        self, session: Annotated[AsyncSession, Dependency]
    ) -> list[PlaceResponse]:
        service = PlaceService(session)
        return await service.list()

    # Static routes must be declared before the /{place_id:int} catch-all
    @get("/nearby")
    async def nearby_places(
        self,
        longitude: Annotated[
            float, QueryParameter(ge=-180, le=180, description="Center longitude")
        ],
        latitude: Annotated[float, QueryParameter(ge=-90, le=90, description="Center latitude")],
        radius_km: Annotated[
            float, QueryParameter(gt=0, le=5000, description="Search radius in km")
        ] = 50.0,
        limit: Annotated[int, QueryParameter(ge=1, le=100)] = 20,
        # Litestar injects this dependency; the default only satisfies Python's
        # parameter-ordering rule (required params cannot follow defaulted ones).
        session: Annotated[AsyncSession, Dependency] = None,  # type: ignore[assignment]
    ) -> list[NearbyPlace]:
        service = PlaceService(session)
        return await service.nearby(longitude, latitude, radius_km, limit)

    @get("/{place_id:int}")
    async def get_place(
        self,
        place_id: Annotated[int, PathParameter(description="Place ID")],
        session: Annotated[AsyncSession, Dependency],
    ) -> PlaceResponse:
        service = PlaceService(session)
        return await service.get(place_id)

    @post(status_code=201)
    async def create_place(
        self,
        data: Annotated[PlaceCreate, Body(description="Place to create")],
        session: Annotated[AsyncSession, Dependency],
    ) -> PlaceResponse:
        service = PlaceService(session)
        return await service.create(data.name, data.description, data.longitude, data.latitude)

    @delete("/{place_id:int}", status_code=204)
    async def delete_place(
        self,
        place_id: Annotated[int, PathParameter(description="Place ID")],
        session: Annotated[AsyncSession, Dependency],
    ) -> None:
        service = PlaceService(session)
        await service.delete(place_id)
