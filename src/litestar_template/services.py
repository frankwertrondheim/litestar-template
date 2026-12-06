from __future__ import annotations

from litestar.exceptions import NotFoundException
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

import json

from geoalchemy2.shape import from_shape, to_shape

from .models import Area, Place
from .schemas import AreaResponse, NearbyPlace, PlaceResponse


def _parse_bbox(bbox: str) -> tuple[float, float, float, float]:
    """Parse an OGC-style bbox string ``minX,minY,maxX,maxY``."""
    try:
        min_x, min_y, max_x, max_y = (float(v) for v in bbox.split(","))
    except ValueError as exc:
        raise NotFoundException(
            f"Invalid bbox '{bbox}', expected minX,minY,maxX,maxY"
        ) from exc
    return min_x, min_y, max_x, max_y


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

    async def geojson_features(
        self, bbox: str | None = None, limit: int = 100
    ) -> list[dict[str, object]]:
        """Return places as OGC GeoJSON Features, optionally filtered by bbox."""
        stmt = (
            select(Place, func.ST_X(Place.location), func.ST_Y(Place.location))
            .order_by(Place.id)
            .limit(limit)
        )
        if bbox:
            min_x, min_y, max_x, max_y = _parse_bbox(bbox)
            # ST_MakeEnvelope builds the query box in WGS84 (SRID 4326).
            envelope = func.ST_MakeEnvelope(min_x, min_y, max_x, max_y, 4326)
            stmt = stmt.where(func.ST_Intersects(Place.location, envelope))
        result = await self._session.execute(stmt)
        return [
            self._to_feature(place, lon, lat) for place, lon, lat in result.all()
        ]

    async def geojson_feature(self, place_id: int) -> dict[str, object]:
        """Return a single place as an OGC GeoJSON Feature."""
        result = await self._session.execute(
            select(Place, func.ST_X(Place.location), func.ST_Y(Place.location)).where(
                Place.id == place_id
            )
        )
        row = result.first()
        if row is None:
            raise NotFoundException(f"Place {place_id} not found")
        place, lon, lat = row
        return self._to_feature(place, lon, lat)

    @staticmethod
    def _to_feature(place: Place, longitude: float, latitude: float) -> dict[str, object]:
        return {
            "type": "Feature",
            "id": str(place.id),
            "properties": {"name": place.name, "description": place.description},
            "geometry": {
                "type": "Point",
                "coordinates": [longitude, latitude],
            },
        }

class AreaService:
    """Database-backed service for polygon areas of varied geometry types."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def list(self, kind: str | None = None) -> list[AreaResponse]:
        stmt = select(Area, func.ST_AsGeoJSON(Area.shape)).order_by(Area.id)
        if kind:
            stmt = stmt.where(Area.kind == kind)
        result = await self._session.execute(stmt)
        return [self._to_response(area, geojson) for area, geojson in result.all()]

    async def get(self, area_id: int) -> AreaResponse:
        result = await self._session.execute(
            select(Area, func.ST_AsGeoJSON(Area.shape)).where(Area.id == area_id)
        )
        row = result.first()
        if row is None:
            raise NotFoundException(f"Area {area_id} not found")
        area, geojson = row
        return self._to_response(area, geojson)

    async def create(
        self, name: str, kind: str, description: str, geometry: dict
    ) -> AreaResponse:
        shape = to_shape(func.ST_GeomFromGeoJSON(json.dumps(geometry)))
        area = Area(
            name=name,
            kind=kind or shape.geom_type,
            description=description,
            shape=from_shape(shape, srid=4326),
        )
        self._session.add(area)
        await self._session.commit()
        result = await self._session.execute(
            select(func.ST_AsGeoJSON(Area.shape)).where(Area.id == area.id)
        )
        return self._to_response(area, result.scalar_one())

    async def delete(self, area_id: int) -> None:
        area = await self._session.get(Area, area_id)
        if area is None:
            raise NotFoundException(f"Area {area_id} not found")
        await self._session.delete(area)
        await self._session.commit()

    @staticmethod
    def _to_response(area: Area, geojson: str) -> AreaResponse:
        geometry = json.loads(geojson)
        return AreaResponse(
            id=area.id,
            name=area.name,
            kind=area.kind or geometry.get("type", ""),
            description=area.description,
            geometry=geometry,
        )




