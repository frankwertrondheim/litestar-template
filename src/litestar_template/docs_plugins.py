"""Custom OpenAPI render plugins that embed an interactive places map.

Litestar's built-in Swagger/ReDoc plugins render plain doc pages. These
subclasses reuse their rendering and inject a Leaflet/OpenStreetMap panel
that plots geometry data dynamically:

* On page load it shows all places from the OGC GeoJSON endpoint.
* In Swagger UI, expanding an operation and clicking "Try it out" ->
  "Execute" re-fetches that endpoint and re-plots whatever geometry the
  response contains (GET requests only).
"""

from litestar.openapi.plugins import RedocRenderPlugin, SwaggerRenderPlugin

# Leaflet assets + the map panel markup/JS injected into the docs pages.
_MAP_ASSETS = """
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css"/>
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
"""

_MAP_PANEL = """
<div id="places-map-panel" style="position:fixed;bottom:16px;right:16px;z-index:9999;
     width:340px;height:260px;border:2px solid #1b2733;border-radius:8px;
     overflow:hidden;box-shadow:0 4px 16px rgba(0,0,0,.35);background:#fff;">
  <div id="places-map-header" style="background:#1b2733;color:#fff;font:12px sans-serif;
       padding:4px 8px;display:flex;justify-content:space-between;align-items:center;">
    <span id="places-map-title" title="Map data source">&#128506; All places</span>
    <span style="cursor:pointer;padding:0 4px;" onclick="togglePlacesMap()" title="Collapse/expand">&#8722;</span>
  </div>
  <div id="places-map" style="height:calc(100% - 24px);"></div>
</div>
<script>
(function () {
  var map = L.map('places-map').setView([59.91, 10.75], 4);
  L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
    maxZoom: 19,
    attribution: '&copy; OpenStreetMap contributors'
  }).addTo(map);
  var layer = null;

  function setTitle(t) {
    var el = document.getElementById('places-map-title');
    if (el) el.innerHTML = '&#128506; ' + t;
  }

  function popupFor(props) {
    var p = props || {};
    var html = '<strong>' + (p.name || '') + '</strong>';
    if (p.kind) html += '<br><em>' + p.kind + '</em>';
    if (p.description) html += '<br>' + p.description;
    return html;
  }

  function plot(items, title) {
    if (layer) { map.removeLayer(layer); layer = null; }
    if (!items.length) { setTitle(title + ' (no geometry)'); return; }
    layer = L.featureGroup(items.map(function (it) {
      if (it.geojson) {
        return L.geoJSON(it.geojson, {
          style: {color: '#1b6ec2', weight: 2, fillOpacity: 0.15},
          onEachFeature: function (f, l) { l.bindPopup(popupFor(f.properties)); }
        });
      }
      return L.marker([it.lat, it.lon]).bindPopup(popupFor(it));
    })).addTo(map);
    map.fitBounds(layer.getBounds().pad(0.2));
    setTitle(title + ' (' + items.length + ')');
    map.invalidateSize();
  }

  // Recursively extract plottable items from GeoJSON geometries/features or
  // plain objects carrying longitude/latitude or geometry fields.
  function extract(data) {
    var items = [];
    var POLY_TYPES = ['Polygon', 'MultiPolygon', 'GeometryCollection'];
    function pushPoint(lon, lat, props) {
      if (typeof lon === 'number' && typeof lat === 'number') {
        items.push({lon: lon, lat: lat, name: (props || {}).name,
                    description: (props || {}).description, kind: (props || {}).kind});
      }
    }
    function walk(node) {
      if (!node || typeof node !== 'object') return;
      if (Array.isArray(node)) { node.forEach(walk); return; }
      if (node.type === 'Feature') {
        var g = node.geometry;
        if (!g) return;
        if (g.type === 'Point') pushPoint(g.coordinates[0], g.coordinates[1], node.properties);
        else if (POLY_TYPES.indexOf(g.type) !== -1)
          items.push({geojson: g, name: (node.properties || {}).name,
                      description: (node.properties || {}).description, kind: (node.properties || {}).kind});
        return;
      }
      if (node.type === 'FeatureCollection') { (node.features || []).forEach(walk); return; }
      if (POLY_TYPES.indexOf(node.type) !== -1) {
        items.push({geojson: node, name: node.name, description: node.description, kind: node.kind});
        return;
      }
      if (node.geometry && typeof node.geometry === 'object') {
        var gg = node.geometry;
        if (gg.type === 'Point') pushPoint(gg.coordinates[0], gg.coordinates[1], node);
        else if (POLY_TYPES.indexOf(gg.type) !== -1)
          items.push({geojson: gg, name: node.name, description: node.description, kind: node.kind});
        return;
      }
      if (typeof node.longitude === 'number' && typeof node.latitude === 'number') {
        pushPoint(node.longitude, node.latitude, node);
        return;
      }
      Object.keys(node).forEach(function (k) { walk(node[k]); });
    }
    walk(data);
    return items;
  }

  // Use the pristine fetch so re-plots never re-trigger the execute hook.
  var rawFetch = window.fetch.bind(window);

  function fetchUrl(url, title) {
    rawFetch(url, {headers: {Accept: 'application/json'}})
      .then(function (r) {
        if (!r.ok) throw new Error('HTTP ' + r.status);
        return r.json();
      })
      .then(function (data) { plot(extract(data), title); })
      .catch(function () { setTitle(title + ' (unavailable)'); });
  }

  // Default view: everything from the OGC GeoJSON endpoint.
  fetchUrl('/ogc/collections/places/items?limit=500', 'All places');

  // Swagger UI hook: intercept the requests Swagger UI sends on "Execute"
  // (fetch and/or XHR, depending on version) and re-plot the response.
  // This avoids depending on swagger-ui's internal EventBus, which is not
  // exposed as a global in the UMD bundle.
  var lastExec = {url: null, at: 0};

  function noteExec(url) {
    if (!url) return;
    try { url = new URL(url, location.href); } catch (e) { return; }
    if (url.origin !== location.origin) return;
    if (url.pathname.indexOf('/ogc/collections/places/items') === 0) return;
    lastExec = {url: url.pathname + url.search, at: Date.now()};
  }

  function maybePlotExec() {
    if (!lastExec.url || Date.now() - lastExec.at > 15000) return;
    var url = lastExec.url;
    lastExec.url = null;
    fetchUrl(url, 'GET ' + url.split('?')[0]);
  }

  var origFetch = window.fetch;
  window.fetch = function (input, init) {
    var url = typeof input === 'string' ? input : (input && input.url) || '';
    var method = ((init && init.method) || (input && input.method) || 'GET').toUpperCase();
    if (method === 'GET') noteExec(url);
    var p = origFetch.apply(this, arguments);
    if (method === 'GET') p.then(maybePlotExec).catch(function () {});
    return p;
  };

  var origOpen = XMLHttpRequest.prototype.open;
  XMLHttpRequest.prototype.open = function (method, url) {
    if (String(method).toUpperCase() === 'GET') noteExec(url);
    return origOpen.apply(this, arguments);
  };
})();

function togglePlacesMap() {
  var m = document.getElementById('places-map');
  var h = document.getElementById('places-map-header').lastElementChild;
  if (m.style.display === 'none') { m.style.display = 'block'; h.innerHTML = '&#8722;'; }
  else { m.style.display = 'none'; h.innerHTML = '+'; }
}
</script>
"""


class MapSwaggerRenderPlugin(SwaggerRenderPlugin):
    """Swagger UI with an embedded, endpoint-aware places map panel."""

    def render(self, request, openapi_schema):
        html = super().render(request, openapi_schema).decode()
        html = html.replace("</head>", _MAP_ASSETS + "</head>", 1)
        html = html.replace("</body>", _MAP_PANEL + "</body>", 1)
        return html.encode()


class MapRedocRenderPlugin(RedocRenderPlugin):
    """ReDoc with an embedded places map panel.

    ReDoc has no execution hook (it never sends requests), so the panel
    there stays on the default "all places" view.
    """

    def render(self, request, openapi_schema):
        html = super().render(request, openapi_schema).decode()
        html = html.replace("</head>", _MAP_ASSETS + "</head>", 1)
        html = html.replace("</body>", _MAP_PANEL + "</body>", 1)
        return html.encode()