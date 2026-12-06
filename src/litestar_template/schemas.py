from dataclasses import dataclass


@dataclass
class PlaceResponse:
    id: int
    name: str
    description: str
    longitude: float
    latitude: float


@dataclass
class PlaceCreate:
    name: str
    description: str = ""
    longitude: float = 0.0
    latitude: float = 0.0


@dataclass
class NearbyPlace(PlaceResponse):
    distance_km: float


@dataclass
class AreaResponse:
    id: int
    name: str
    kind: str
    description: str
    # GeoJSON geometry: Polygon, MultiPolygon, GeometryCollection, ...
    geometry: dict


@dataclass
class AreaCreate:
    name: str
    # GeoJSON geometry object (Polygon, MultiPolygon, GeometryCollection, ...)
    geometry: dict
    kind: str = ""
    description: str = ""
