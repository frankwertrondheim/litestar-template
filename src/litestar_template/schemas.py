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
