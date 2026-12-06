from litestar.exceptions import NotFoundException
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from .models import Place
from .schemas import NearbyPlace, PlaceResponse


class PlaceService:
    """Database-backed service for geographic places."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    @staticmethod
    def _to_response(place: Place, longitude: float, latitude: float) -> PlaceResponse:
        return PlaceResponse(
            id=place.id,
            name=place.name,
            description=place.description,
            longitude=longitude,
            latitude=latitude,
        )

    async def list(self) -> list[PlaceResponse]:
        result = await self._session.execute(
            select(Place, func.ST_X(Place.location), func.ST_Y(Place.location)).order_by(Place.id)
        )
        return [self._to_response(place, lon, lat) for place, lon, lat in result.all()]

    async def get(self, place_id: int) -> PlaceResponse:
        result = await self._session.execute(
            select(Place, func.ST_X(Place.location), func.ST_Y(Place.location)).where(
                Place.id == place_id
            )
        )
        row = result.first()
        if row is None:
            raise NotFoundException(f"Place {place_id} not found")
        place, lon, lat = row
        return self._to_response(place, lon, lat)

    async def create(
        self, name: str, description: str, longitude: float, latitude: float
    ) -> PlaceResponse:
        place = Place(
            name=name,
            description=description,
            location=func.ST_SetSRID(func.ST_MakePoint(longitude, latitude), 4326),
        )
        self._session.add(place)
        await self._session.commit()
        return PlaceResponse(
            id=place.id,
            name=place.name,
            description=place.description,
            longitude=longitude,
            latitude=latitude,
        )

    async def nearby(
        self, longitude: float, latitude: float, radius_km: float, limit: int
    ) -> "list[NearbyPlace]":
        # ST_DistanceSphere returns meters; convert to kilometers
        distance = (
            func.ST_DistanceSphere(
                Place.location, func.ST_SetSRID(func.ST_MakePoint(longitude, latitude), 4326)
            )
            / 1000.0
        )
        result = await self._session.execute(
            select(Place, func.ST_X(Place.location), func.ST_Y(Place.location), distance)
            .where(distance <= radius_km)
            .order_by(distance)
            .limit(limit)
        )
        return [
            NearbyPlace(
                id=place.id,
                name=place.name,
                description=place.description,
                longitude=lon,
                latitude=lat,
                distance_km=round(dist, 2),
            )
            for place, lon, lat, dist in result.all()
        ]

    async def delete(self, place_id: int) -> None:
        place = await self._session.get(Place, place_id)
        if place is None:
            raise NotFoundException(f"Place {place_id} not found")
        await self._session.delete(place)
        await self._session.commit()
