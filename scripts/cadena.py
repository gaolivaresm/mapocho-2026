import json, numpy as np, heapq
from rutas import DATA, RES
from shapely.geometry import LineString, Point
from shapely.ops import linemerge
from pyproj import Transformer
d = json.load(open(DATA / 'osm' / 'rios.json'))
fw = Transformer.from_crs(4326, 32719, always_xy=True).transform
bw = Transformer.from_crs(32719, 4326, always_xy=True).transform
def segs(name): return [[fw(p['lon'], p['lat']) for p in e['geometry']] for e in d['elements'] if e['tags'].get('name') == name]
mp = max(linemerge([LineString(s) for s in segs('Río Mapocho')]).geoms, key=lambda g: g.length)
# Maipo graph
G = {}
key = lambda c: (round(c[0]), round(c[1]))
for s in segs('Río Maipo'):
    for a, b in zip(s[:-1], s[1:]):
        w = np.hypot(a[0]-b[0], a[1]-b[1]); ka, kb = key(a), key(b)
        G.setdefault(ka, []).append((kb, w)); G.setdefault(kb, []).append((ka, w))
nodes = np.array(list(G.keys()), float)
near = lambda xy: tuple(nodes[np.argmin(((nodes-xy)**2).sum(1))].astype(int))
src = near(mp.coords[-1]); dst = near(fw(-71.628, -33.613))
dist = {src: 0}; prev = {}; pq = [(0, src)]
while pq:
    dd, u = heapq.heappop(pq)
    if u == dst: break
    if dd > dist[u]: continue
    for v, w in G[u]:
        if dd + w < dist.get(v, 1e18): dist[v] = dd + w; prev[v] = u; heapq.heappush(pq, (dd + w, v))
path = [dst]
while path[-1] != src: path.append(prev[path[-1]])
path = path[::-1]
print('gap mapocho end -> maipo node m', round(np.hypot(*(np.array(mp.coords[-1]) - src))))
# start chain at Los Almendros
LA = Point(fw(-70.4508, -33.3703)); s0 = mp.project(LA)
mcoords = [c for c in mp.coords if mp.project(Point(c)) >= s0]
mcoords = [tuple(mp.interpolate(s0).coords[0])] + mcoords
chain = LineString(mcoords + [tuple(p) for p in path])
Lmap = LineString(mcoords).length
print('Mapocho LA->confluencia km', round(Lmap/1000, 1), ' total hasta mar km', round(chain.length/1000, 1))
conf = bw(*mp.coords[-1]); print('confluencia', np.round(conf, 4))
_m = linemerge([LineString(s) for s in segs('Estero El Arrayán')])
arr = max(_m.geoms, key=lambda g: g.length) if _m.geom_type.startswith('Multi') else _m
ends = [Point(arr.coords[0]), Point(arr.coords[-1])]
ea = min(ends, key=lambda p: chain.distance(p))
pts = {
 'Los Almendros (DGA)': (-70.4508, -33.3703),
 'Confluencia El Arrayán': bw(ea.x, ea.y),
 'Lo Barnechea / La Dehesa': (-70.515, -33.356),
 'Vitacura (Lo Curro)': (-70.575, -33.385),
 'Providencia (Costanera Center)': (-70.606, -33.417),
 'Plaza Baquedano': (-70.634, -33.436),
 'Estación Mapocho (Santiago)': (-70.655, -33.432),
 'Renca / Quinta Normal': (-70.705, -33.428),
 'Pudahuel (Ruta 68)': (-70.765, -33.447),
 'Zanjón de la Aguada': (-70.790, -33.463),
 'PTAS La Farfana': (-70.815, -33.476),
 'Rinconada de Maipú (DGA)': (-70.860, -33.505),
 'PTAS Mapocho-Trebal': (-70.865, -33.565),
 'Peñaflor (canal Tronco)': (-70.885, -33.605),
 'Talagante': (-70.935, -33.660),
 'El Monte (La Patera)': (-71.010, -33.685),
 'Confluencia Maipo': conf,
 'Maipo frente a Melipilla': (-71.205, -33.710),
 'San Pedro / Cabimbao': (-71.420, -33.786),
 'Desembocadura (Llolleo–Santo Domingo)': (-71.628, -33.613),
}
out = []
for k, (lon, lat) in pts.items():
    p = Point(fw(lon, lat)); s = chain.project(p)
    out.append(dict(nombre=k, km=round(s/1000, 2), off_m=round(chain.distance(p)), lon=lon, lat=lat))
    print(f"{k:42s} km {s/1000:6.1f}  off {chain.distance(p):6.0f} m")
# chain polyline in lon/lat with km every 250 m
S = np.arange(0, chain.length, 250.0)
poly = [[round(v, 5) for v in bw(*chain.interpolate(s).coords[0])] + [round(s/1000, 2)] for s in S]
json.dump(dict(Lmapocho_km=Lmap/1000, Ltot_km=chain.length/1000, puntos=out, linea=poly), open(RES / 'modelo' / 'cadena.json', 'w'))
