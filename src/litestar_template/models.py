from geoalchemy2 import Geometry
from sqlalchemy import Integer, String, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from .schemas import NearbyPlace, PlaceCreate, PlaceResponse

__all__ = ["Base", "Place", "Area", "NearbyPlace", "PlaceCreate", "PlaceResponse"]


class Base(DeclarativeBase):
    pass


class Place(Base):
    """A geographic place stored with a PostGIS point geometry (WGS84)."""

    __tablename__ = "places"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str] = mapped_column(Text, default="", nullable=False)
    # Geometry column: point in WGS84 (SRID 4326)
    location: Mapped[str] = mapped_column(
        Geometry(geometry_type="POINT", srid=4326), nullable=False
    )


class Area(Base):
    """A geographic area with polygon geometries of varied types.

    ``shape`` is an untyped GEOMETRY column (SRID 4326), so it can hold
    POLYGON, MULTIPOLYGON, GEOMETRYCOLLECTION, etc. ``kind`` records the
    intended geometry type for documentation/filtering.
    """

    __tablename__ = "areas"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    kind: Mapped[str] = mapped_column(String(50), default="", nullable=False)
    description: Mapped[str] = mapped_column(Text, default="", nullable=False)
    shape: Mapped[str] = mapped_column(
        Geometry(geometry_type="GEOMETRY", srid=4326), nullable=False
    )
