"""Sentinel-2 L2A: nieve en la cuenca alta, cuerpos de agua de la faena y anomalía de color del río.
Uso: python proc_s2.py OUTDIR
"""
import sys, os, json, urllib.request, urllib.parse
import numpy as np, pandas as pd, xarray as xr
import pystac_client, odc.stac
from pyproj import Transformer
from shapely.geometry import LineString, box, mapping
from shapely.ops import transform, linemerge
from rasterio.features import rasterize
from scipy import ndimage
from affine import Affine
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
BBOX = [-70.62, -33.45, -70.20, -33.08]            # Santiago oriente + Los Bronces
CRS = "EPSG:32719"
T0, T1 = "2026-10-15", "2026-12-23"
SNOW_BOX = [-70.42, -33.30, -70.20, -33.08]        # cuenca alta San Francisco / Molina (aprox.)
MINE_BOX = [-70.38, -33.22, -70.22, -33.10]        # área Los Bronces

cat = pystac_client.Client.open("https://earth-search.aws.element84.com/v1")
items = list(cat.search(collections=["sentinel-2-l2a"], bbox=BBOX, datetime=f"{T0}/{T1}",
                        query={"eo:cloud_cover": {"lt": 85}}).items())
# un ítem por fecha (evitar duplicados de procesamiento)
seen, its = set(), []
for it in sorted(items, key=lambda i: i.datetime):
    k = it.datetime.strftime("%Y-%m-%d")
    if k not in seen: seen.add(k); its.append(it)
print(len(its), "escenas")

ds = odc.stac.load(its, bands=["blue", "green", "red", "nir", "swir16", "scl"], bbox=BBOX,
                   crs=CRS, resolution=10, groupby="solar_day", chunks={})
import pickle
CACHE = f"{OUT}/s2_cube.pkl"
if os.path.exists(CACHE):
    ds = pickle.load(open(CACHE, "rb"))
else:
    ds = ds.compute().drop_vars("spatial_ref", errors="ignore"); pickle.dump(ds, open(CACHE, "wb"), protocol=4)
x, y = ds.x.values, ds.y.values
fwd = Transformer.from_crs("EPSG:4326", CRS, always_xy=True).transform

def boxmask(b):
    x0, y0 = fwd(b[0], b[1]); x1, y1 = fwd(b[2], b[3])
    X, Y = np.meshgrid(x, y)
    return (X >= x0) & (X <= x1) & (Y >= y0) & (Y <= y1)

snow_m, mine_m = boxmask(SNOW_BOX), boxmask(MINE_BOX)

# --- ríos desde OSM (Overpass) ---
osm = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "osm", "osm.json")))
rivers = {}
for w in osm["elements"]:
    nm = w.get("tags", {}).get("name", "?")
    ln = transform(fwd, LineString([(p["lon"], p["lat"]) for p in w["geometry"]]))
    rivers.setdefault(nm, []).append(ln)
json.dump({k: len(v) for k, v in rivers.items()}, open(f"{OUT}/osm_rios.json", "w"))
print({k: len(v) for k, v in rivers.items()})

geo = dict(out_shape=(len(y), len(x)),
           transform=Affine(x[1]-x[0], 0, x[0]-(x[1]-x[0])/2, 0, y[1]-y[0], y[0]-(y[1]-y[0])/2))
# segmentos de 1 km a lo largo del Mapocho y del San Francisco, buffer 12 m (núcleo del cauce)
segs = []
for nm, lines in rivers.items():
    merged = linemerge(lines)
    parts = list(merged.geoms) if merged.geom_type == "MultiLineString" else [merged]
    for pi, ln in enumerate(parts):
        # orientar de aguas arriba (mayor altitud ~ más al este) a aguas abajo
        if ln.coords[0][0] < ln.coords[-1][0]:
            ln = LineString(list(ln.coords)[::-1])
        L = ln.length
        for d in np.arange(0, L, 1000):
            from shapely.ops import substring
            sg = substring(ln, d, min(d + 1000, L))
            c = transform(Transformer.from_crs(CRS, "EPSG:4326", always_xy=True).transform, sg.centroid)
            segs.append(dict(rio=nm, parte=pi, km=d / 1000, lon=c.x, lat=c.y,
                             mask=rasterize([(mapping(sg.buffer(12)), 1)], **geo).astype(bool)))
print(len(segs), "segmentos de río")

rows, rrows = [], []
for t in ds.time.values:
    d = ds.sel(time=t)
    scl = d.scl.values
    clear = np.isin(scl, [2, 4, 5, 6, 7, 11])          # incluye nieve(11) y agua(6)
    # reflectancia = DN*1e-4 (earthsearch:boa_offset_applied=True: el offset -0.1 ya está aplicado al DN); DN 0 = sin dato
    g, r, b, n, s = [np.where(d[v].values > 0, d[v].values.astype("f4") * 1e-4, np.nan)
                     for v in ["green", "red", "blue", "nir", "swir16"]]
    clear &= np.isfinite(g) & np.isfinite(s)
    ndsi = (g - s) / (g + s + 1e-6)
    mndwi = ndsi  # misma fórmula (G, SWIR1)
    ndwi = (g - n) / (g + n + 1e-6)
    sm = snow_m & clear
    snow = (ndsi > 0.4) & (n > 0.11) & sm
    rec = dict(fecha=str(t)[:10],
               nieve_valido_frac=sm.sum() / snow_m.sum(),
               nieve_frac=snow.sum() / max(sm.sum(), 1),
               nieve_km2=snow.sum() * 1e-4)
    # agua en la faena: ndwi>0 y no nieve (piscinas/tranques suelen tener ndwi alto y swir bajo)
    mm = mine_m & clear
    water = (ndwi > 0.05) & (s < 0.08) & mm & ~snow
    lab, nl = ndimage.label(water)
    if nl:
        sizes = ndimage.sum(water, lab, range(1, nl + 1))
        rec["agua_faena_km2"] = sizes[sizes >= 20].sum() * 1e-4
        rec["agua_faena_mayor_ha"] = sizes.max() * 0.01
    rec["faena_valido_frac"] = mm.sum() / mine_m.sum()
    rows.append(rec)
    for sg in segs:
        m = sg["mask"] & np.isin(scl, [2, 4, 5, 6, 7]) & np.isfinite(r)
        if m.sum() < 15: continue
        rrows.append(dict(fecha=rec["fecha"], rio=sg["rio"], parte=sg["parte"], km=sg["km"],
                          lon=sg["lon"], lat=sg["lat"], n=int(m.sum()),
                          B=np.nanmedian(b[m]), G=np.nanmedian(g[m]), R=np.nanmedian(r[m]),
                          N=np.nanmedian(n[m]), S=np.nanmedian(s[m])))

pd.DataFrame(rows).to_csv(f"{OUT}/escenas.csv", index=False)
rv = pd.DataFrame(rrows)
rv["R_G"] = rv.R / rv.G; rv["B_G"] = rv.B / rv.G
rv.to_csv(f"{OUT}/rio_segmentos.csv", index=False)

# quicklooks RGB faena y río para fechas despejadas
def rgb(d, sl):
    a = np.dstack([d.red.values[sl], d.green.values[sl], d.blue.values[sl]]).astype("f4") * 1e-4
    return np.clip(a / 0.3, 0, 1) ** 0.8
fwdi = lambda lon, lat: fwd(lon, lat)
def window(b):
    x0, y0 = fwd(b[0], b[1]); x1, y1 = fwd(b[2], b[3])
    ix = np.where((x >= x0) & (x <= x1))[0]; iy = np.where((y >= y0) & (y <= y1))[0]
    return (slice(iy.min(), iy.max()), slice(ix.min(), ix.max()))
WINS = {"faena": MINE_BOX, "sanfrancisco_mapocho": [-70.50, -33.40, -70.30, -33.20]}
sc = pd.DataFrame(rows)
for nm, b in WINS.items():
    sl = window(b)
    for t in ds.time.values:
        f = str(t)[:10]
        fr = sc.set_index("fecha").loc[f, "faena_valido_frac" if nm == "faena" else "nieve_valido_frac"]
        if fr < 0.7: continue
        plt.imsave(f"{OUT}/rgb_{nm}_{f}.png", rgb(ds.sel(time=t), sl))
print("ok")
