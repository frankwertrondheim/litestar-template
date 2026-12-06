"""Add areas table with polygon geometries of varied types.

Covers POLYGON, MULTIPOLYGON and GEOMETRYCOLLECTION (mixed) geometries.
"""

from collections.abc import Sequence

import geoalchemy2
import sqlalchemy as sa
from alembic import op

revision: str = "0002_areas"
down_revision: str | None = "0001_initial"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "areas",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("name", sa.String(length=200), nullable=False),
        sa.Column("kind", sa.String(length=50), nullable=False, server_default=""),
        sa.Column("description", sa.Text(), nullable=False, server_default=""),
        # Untyped geometry column: accepts POLYGON, MULTIPOLYGON,
        # GEOMETRYCOLLECTION, ... (SRID 4326 enforced by PostGIS check).
        sa.Column(
            "shape",
            geoalchemy2.Geometry(geometry_type="GEOMETRY", srid=4326),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    # Sample data: varied geometry types around Norway.
    op.execute(
        """
        INSERT INTO areas (name, kind, description, shape) VALUES
        ('Oslosentrum', 'polygon', 'Simple square polygon around central Oslo',
         ST_SetSRID(ST_GeomFromGeoJSON('{"type":"Polygon","coordinates":[[[10.70,59.89],[10.82,59.89],[10.82,59.95],[10.70,59.95],[10.70,59.89]]]}'), 4326)),
        ('Sørkedalsområdet', 'polygon', 'Polygon with a hole (exclave)',
         ST_SetSRID(ST_GeomFromGeoJSON('{"type":"Polygon","coordinates":[[[10.60,59.92],[10.72,59.92],[10.72,60.00],[10.60,60.00],[10.60,59.92]],[[10.64,59.95],[10.68,59.95],[10.68,59.98],[10.64,59.98],[10.64,59.95]]]}'), 4326)),
        ('Vestland øyer', 'multipolygon', 'Two separate island polygons',
         ST_SetSRID(ST_GeomFromGeoJSON('{"type":"MultiPolygon","coordinates":[[[[5.20,60.30],[5.40,60.30],[5.40,60.45],[5.20,60.45],[5.20,60.30]]],[[[5.50,60.10],[5.65,60.10],[5.65,60.22],[5.50,60.22],[5.50,60.10]]]]}'), 4326)),
        ('Midt-Norge blanding', 'geometrycollection', 'Mixed polygon + point collection',
         ST_SetSRID(ST_GeomFromGeoJSON('{"type":"GeometryCollection","geometries":[{"type":"Polygon","coordinates":[[[9.90,63.30],[10.60,63.30],[10.60,63.60],[9.90,63.60],[9.90,63.30]]]},{"type":"Point","coordinates":[10.3951,63.4305]}]}'), 4326))
        ON CONFLICT DO NOTHING;
        """
    )


def downgrade() -> None:
    op.drop_table("areas")