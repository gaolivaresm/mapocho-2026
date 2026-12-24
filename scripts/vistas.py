"""Vistas para el informe: mapa base S2 color real, recortes antes/después, nieve, y coordenadas de píxel.
Uso: python vistas.py OUTDIR VISTASDIR"""
import sys, os, json, pickle, numpy as np
from pyproj import Transformer
from PIL import Image
OUT, V = sys.argv[1], sys.argv[2]; os.makedirs(V, exist_ok=True)
ds = pickle.load(open(f"{OUT}/s2_cube.pkl", "rb"))
x, y = ds.x.values, ds.y.values
fwd = Transformer.from_crs("EPSG:4326", "EPSG:32719", always_xy=True).transform
day = lambda f: ds.isel(time=[str(t)[:10] for t in ds.time.values].index(f))

def rgb(d, sl, gain=3.2):
    a = np.dstack([d[b].values[sl] for b in ["red", "green", "blue"]]).astype("f4") * 1e-4
    return (np.clip(a * gain, 0, 1) ** 0.85 * 255).astype("u1")
def falso(d, sl):  # SWIR-NIR-rojo: nieve cian, agua oscura, roca/relaves pardos
    a = np.dstack([d[b].values[sl] for b in ["swir16", "nir", "red"]]).astype("f4") * 1e-4
    return (np.clip(a * 2.6, 0, 1) ** 0.85 * 255).astype("u1")
def win(b):
    x0, y0 = fwd(b[0], b[1]); x1, y1 = fwd(b[2], b[3])
    ix = np.where((x >= x0) & (x <= x1))[0]; iy = np.where((y >= y0) & (y <= y1))[0]
    return (slice(iy.min(), iy.max() + 1), slice(ix.min(), ix.max() + 1))
def save(a, name, w=None, q=84):
    im = Image.fromarray(a)
    if w and im.width > w: im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    im.save(f"{V}/{name}.jpg", quality=q, optimize=True, progressive=True); return im.size

meta = {}
# 1. mapa base completo (28-11, despejado) a ~25 m
FULL = [-70.62, -33.45, -70.20, -33.08]
sl = win(FULL)
meta["base"] = dict(bbox=FULL, size=save(rgb(day("2026-11-28"), sl, gain=2.6), "base_28nov", w=1500))

# proyección lon/lat -> fracción de imagen (0..1) en la grilla UTM del mapa base
xs, ys = x[sl[1]], y[sl[0]]
def frac(lon, lat):
    X, Y = fwd(lon, lat)
    return [round((X - xs[0]) / (xs[-1] - xs[0]), 5), round((Y - ys[0]) / (ys[-1] - ys[0]), 5)]
osm = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "osm", "osm.json")))
rios = {}
for w in osm["elements"]:
    nm = w["tags"].get("name", "?")
    rios.setdefault(nm, []).append([frac(p["lon"], p["lat"]) for p in w["geometry"][::2]])
meta["rios"] = rios
pts = {
    "Mapocho en Los Almendros (DGA 05722002-3)": (-70.4508, -33.3703),
    "Estero Arrayán en La Montosa (DGA 05722001-5)": (-70.4561, -33.3256),
    "San Francisco antes junta Yerba Loca (DGA 05721016-8)": (-70.3572, -33.3086),
    "Junta San Francisco + Molina (nace el Mapocho)": (-70.397, -33.374),
}
meta["puntos"] = {k: frac(*v) for k, v in pts.items()}
MINE = [-70.38, -33.22, -70.22, -33.10]
meta["faena_box"] = [frac(MINE[0], MINE[3]), frac(MINE[2], MINE[1])]
SNOW = [-70.42, -33.30, -70.20, -33.08]
meta["nieve_box"] = [frac(SNOW[0], SNOW[3]), frac(SNOW[2], SNOW[1])]

# 2. faena antes / durante (color real)
slm = win(MINE)
for f in ["2026-10-29", "2026-11-28", "2026-12-03"]:
    meta[f"faena_{f}"] = save(rgb(day(f), slm, gain=1.9), f"faena_{f}", w=900)
# 3. cauce San Francisco–Mapocho antes / durante
RIV = [-70.48, -33.40, -70.33, -33.30]
slr = win(RIV)
for f in ["2026-11-13", "2026-11-28", "2026-12-03"]:
    meta[f"cauce_{f}"] = save(rgb(day(f), slr, gain=3.6), f"cauce_{f}", w=900)
# 4. nieve: falso color cuenca alta
sls = win(SNOW)
for f in ["2026-10-29", "2026-11-28"]:
    meta[f"nieve_{f}"] = save(falso(day(f), sls), f"nieve_{f}", w=800)
json.dump(meta, open(f"{V}/meta.json", "w"), ensure_ascii=False)
print(json.dumps({k: v for k, v in meta.items() if k not in ("rios",)}, ensure_ascii=False)[:1500])
print(os.popen(f"du -ch {V}/*.jpg | tail -1").read())
