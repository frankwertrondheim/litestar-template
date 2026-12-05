from sqlalchemy import func, select, text
from sqlalchemy.ext.asyncio import AsyncSession

from litestar.exceptions import NotFoundException

from .models import Place


class PlaceService:
    """Database-backed service for geographic places."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def list(self) -> list[Place]:
        # Use ST_AsText to convert geometry to WKT for easier parsing
        result = await self._session.execute(
            select(Place, func.ST_AsText(Place.location).label("wkt")).order_by(Place.id)
        )
        places = []
        for place, wkt in result.all():
            # Attach WKT to the place object for the controller to use
            place._wkt = wkt
            places.append(place)
        return places

    async def get(self, place_id: int) -> Place:
        result = await self._session.execute(
            select(Place, func.ST_AsText(Place.location).label("wkt")).where(Place.id == place_id)
        )
        row = result.first()
        if row is None:
            raise NotFoundException(f"Place {place_id} not found")
        place, wkt = row
        place._wkt = wkt
        return place

    async def create(self, name: str, description: str, longitude: float, latitude: float) -> Place:
        # Use PostGIS ST_SetSRID + ST_MakePoint to create a geometry
        place = Place(
            name=name,
            description=description,
            location=text(f"ST_SetSRID(ST_MakePoint({longitude}, {latitude}), 4326)"),
        )
        self._session.add(place)
        await self._session.commit()
        # Refresh to get the geometry back from the database
        await self._session.refresh(place)
        # Also fetch WKT
        result = await self._session.execute(
            select(func.ST_AsText(Place.location)).where(Place.id == place.id)
        )
        place._wkt = result.scalar()
        return place

    async def delete(self, place_id: int) -> None:
        place = await self.get(place_id)
        await self._session.delete(place)
        await self._session.commit()