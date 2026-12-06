from typing import Annotated

from litestar import Controller, delete, get, post
from litestar.di import Provide
from litestar.params import Body, Dependency, PathParameter, QueryParameter
from sqlalchemy.ext.asyncio import AsyncSession

from litestar_template.db import get_session
from litestar_template.schemas import AreaCreate, AreaResponse
from litestar_template.services import AreaService


class AreaController(Controller):
    path = "/areas"
    tags = ["areas"]
    dependencies = {"session": Provide(get_session)}

    @get()
    async def list_areas(
        self,
        kind: Annotated[
            str | None,
            QueryParameter(
                description="Filter by geometry kind (polygon, multipolygon, geometrycollection, ...)"
            ),
        ] = None,
        session: Annotated[AsyncSession, Dependency] = None,  # type: ignore[assignment]
    ) -> list[AreaResponse]:
        service = AreaService(session)
        return await service.list(kind)

    @get("/{area_id:int}")
    async def get_area(
        self,
        area_id: Annotated[int, PathParameter(description="Area ID")],
        session: Annotated[AsyncSession, Dependency],
    ) -> AreaResponse:
        service = AreaService(session)
        return await service.get(area_id)

    @post(status_code=201)
    async def create_area(
        self,
        data: Annotated[AreaCreate, Body(description="Area to create")],
        session: Annotated[AsyncSession, Dependency],
    ) -> AreaResponse:
        service = AreaService(session)
        return await service.create(
            data.name, data.kind, data.description, data.geometry
        )

    @delete("/{area_id:int}", status_code=204)
    async def delete_area(
        self,
        area_id: Annotated[int, PathParameter(description="Area ID")],
        session: Annotated[AsyncSession, Dependency],
    ) -> None:
        service = AreaService(session)
        await service.delete(area_id)