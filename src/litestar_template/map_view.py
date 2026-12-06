"""Interactive map view of places, served alongside the API docs.

The page fetches the OGC GeoJSON collection and renders the points on an
OpenStreetMap (Leaflet) map. It is linked from the Swagger UI and ReDoc pages
via a custom HTML banner injected into the docs.
"""

from litestar import get
from litestar.response import Response

MAP_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8"/>
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Places map - Litestar Template API</title>
  <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css"/>
  <style>
    html, body { margin: 0; padding: 0; height: 100%; font-family: sans-serif; }
    #header { padding: 8px 12px; background: #1b2733; color: #fff; font-size: 14px; }
    #header a { color: #7cb3f0; text-decoration: none; }
    #map { height: calc(100% - 36px); width: 100%; }
  </style>
</head>
<body>
  <div id="header">
    <strong>Places map</strong> &mdash; OGC GeoJSON from
    <code>/ogc/collections/places/items</code> &middot;
    <a href="/schema/swagger">API docs</a>
  </div>
  <div id="map"></div>
  <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
  <script>
    const map = L.map('map').setView([59.91, 10.75], 5);
    L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
      maxZoom: 19,
      attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
    }).addTo(map);

    fetch('/ogc/collections/places/items?limit=500')
      .then(r => r.json())
      .then(data => {
        const layers = [];
        data.features.forEach(f => {
          const [lon, lat] = f.geometry.coordinates;
          const marker = L.marker([lat, lon]).bindPopup(
            '<strong>' + (f.properties.name || '') + '</strong><br>' +
            (f.properties.description || '') + '<br><em>' + lat.toFixed(4) + ', ' + lon.toFixed(4) + '</em>'
          );
          layers.push(marker);
        });
        L.featureGroup(layers).addTo(map);
        if (layers.length) {
          map.fitBounds(L.featureGroup(layers).getBounds().pad(0.2));
        }
      })
      .catch(err => { document.getElementById('header').textContent = 'Failed to load places: ' + err; });
  </script>
</body>
</html>
"""

# Banner injected into the Swagger/ReDoc pages linking to the map view.
DOCS_MAP_BANNER = (
    "<div style='position:fixed;top:0;left:0;right:0;z-index:9999;"
    "background:#1b2733;color:#fff;padding:6px 16px;font:14px sans-serif;"
    "text-align:right;'>"
    "<a href='/map' style='color:#7cb3f0;text-decoration:none;font-weight:bold;'>"
    "&#128506; View places on map</a></div>"
)


@get("/map", media_type="text/html", include_in_schema=False)
async def map_view() -> Response[str]:
    """Serve an interactive OpenStreetMap view of all places."""
    return Response(content=MAP_HTML, media_type="text/html")