"""OGC API - Features endpoints for the places collection.

Implements the core of the OGC API - Features standard (Part 1) so generic
OGC clients and map tools can consume the data:

- ``GET /ogc``                  landing page
- ``GET /ogc/conformance``      declared standards
- ``GET /ogc/collections``      list of feature collections
- ``GET /ogc/collections/places/items``  GeoJSON FeatureCollection
- ``GET /ogc/collections/places/items/{feature_id}``  single GeoJSON Feature
"""

from typing import Annotated

from litestar import Controller, get
from litestar.di import Provide
from litestar.openapi.spec import Example
from litestar.params import Dependency, QueryParameter
from litestar.response import Response
from sqlalchemy.ext.asyncio import AsyncSession

from litestar_template.db import get_session
from litestar_template.services import PlaceService

GEOJSON = "application/json; profile=http://www.opengis.net/def/schema/ogc/features/2.0"


class OGCController(Controller):
    path = "/ogc"
    tags = ["ogc"]
    dependencies = {"session": Provide(get_session)}

    @get(media_type="application/json")
    async def landing_page(self) -> dict:
        """OGC API landing page."""
        return {
            "title": "Litestar Template API",
            "description": "A PostGIS-backed places API with OGC API - Features support.",
            "links": [
                {
                    "rel": "self",
                    "type": "application/json",
                    "href": "/ogc",
                    "title": "This document",
                },
                {
                    "rel": "conformance",
                    "type": "application/json",
                    "href": "/ogc/conformance",
                    "title": "Conformance declaration",
                },
                {
                    "rel": "data",
                    "type": "application/json",
                    "href": "/ogc/collections",
                    "title": "Feature collections",
                },
            ],
        }

    @get("/conformance", media_type="application/json")
    async def conformance(self) -> dict:
        """Declares conformance to OGC API - Features core."""
        return {
            "conformsTo": [
                "http://www.opengis.net/spec/ogcapi-features-1/1.0/conf/core",
                "http://www.opengis.net/spec/ogcapi-features-1/1.0/conf/geojson",
                "http://www.opengis.net/spec/ogcapi-features-1/1.0/conf/oas30",
            ]
        }

    @get("/collections", media_type="application/json")
    async def list_collections(self) -> dict:
        """Lists the available feature collections."""
        return {
            "collections": [
                {
                    "id": "places",
                    "title": "Places",
                    "description": "Geographic places stored as WGS84 points (SRID 4326).",
                    "extent": {
                        "spatial": {"bbox": [[-180.0, -90.0, 180.0, 90.0]]},
                        "temporal": {"interval": [[None, None]]},
                    },
                    "itemType": "feature",
                    "links": [
                        {
                            "rel": "items",
                            "type": GEOJSON,
                            "href": "/ogc/collections/places/items",
                        }
                    ],
                }
            ]
        }

    @get("/collections/places/items", media_type=GEOJSON)
    async def list_items(
        self,
        bbox: Annotated[
            str | None,
            QueryParameter(
                description=(
                    "Only features intersecting this bounding box, "
                    "as ``minX,minY,maxX,maxY`` (WGS84 lon/lat)."
                ),
                examples=[Example(value="10.0,59.0,11.0,60.0")],
            ),
        ] = None,
        limit: Annotated[int, QueryParameter(ge=1, le=500)] = 100,
        session: Annotated[AsyncSession, Dependency] = None,  # type: ignore[assignment]
    ) -> Response[dict]:
        """GeoJSON FeatureCollection of places, optionally filtered by bbox."""
        service = PlaceService(session)
        features = await service.geojson_features(bbox=bbox, limit=limit)
        collection = {
            "type": "FeatureCollection",
            "features": features,
            "numberMatched": len(features),
            "numberReturned": len(features),
        }
        return Response(content=collection, media_type=GEOJSON)

    @get("/collections/places/items/{feature_id:int}", media_type=GEOJSON)
    async def get_item(
        self,
        feature_id: int,
        session: Annotated[AsyncSession, Dependency],
    ) -> Response[dict]:
        """A single place as a GeoJSON Feature."""
        service = PlaceService(session)
        feature = await service.geojson_feature(feature_id)
        return Response(content=feature, media_type=GEOJSON)