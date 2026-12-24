"""Figura resumen satelital + centroide del mayor cuerpo de agua en la faena. Uso: python figs.py OUTDIR"""
import sys, pickle, numpy as np, pandas as pd
from scipy import ndimage
from pyproj import Transformer
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
OUT = sys.argv[1]
ds = pickle.load(open(f"{OUT}/s2_cube.pkl", "rb"))
x, y = ds.x.values, ds.y.values
inv = Transformer.from_crs("EPSG:32719", "EPSG:4326", always_xy=True).transform
fwd = Transformer.from_crs("EPSG:4326", "EPSG:32719", always_xy=True).transform
x0, y0 = fwd(-70.38, -33.22); x1, y1 = fwd(-70.22, -33.10)
ix = (x >= x0) & (x <= x1); iy = (y >= y0) & (y <= y1)
cent = []
for f in ["2026-10-29", "2026-11-08", "2026-11-13", "2026-11-28", "2026-12-03", "2026-12-13"]:
    d = ds.sel(time=f, method="nearest")
    g = d.green.values[np.ix_(iy, ix)] * 1e-4; n = d.nir.values[np.ix_(iy, ix)] * 1e-4
    s = d.swir16.values[np.ix_(iy, ix)] * 1e-4; scl = d.scl.values[np.ix_(iy, ix)]
    ok = np.isin(scl, [2, 4, 5, 6, 7]) & (g > 0)
    w = ((g - n) / (g + n + 1e-6) > 0.05) & (s < 0.08) & ok
    lab, nl = ndimage.label(w)
    if not nl: continue
    sz = ndimage.sum(w, lab, range(1, nl + 1))
    for k in np.argsort(sz)[::-1][:3]:
        cy, cx = ndimage.center_of_mass(w, lab, k + 1)
        lon, lat = inv(x[ix][int(cx)], y[iy][int(cy)])
        cent.append(dict(fecha=f, rango=len([c for c in cent if c["fecha"] == f]) + 1,
                         ha=sz[k] * 0.01, lon=round(lon, 4), lat=round(lat, 4)))
pd.DataFrame(cent).to_csv(f"{OUT}/cuerpos_agua_faena.csv", index=False)
print(pd.DataFrame(cent).to_string())

e = pd.read_csv(f"{OUT}/escenas.csv", parse_dates=["fecha"])
r = pd.read_csv(f"{OUT}/rio_segmentos.csv", parse_dates=["fecha"])
full = pd.to_datetime(["2026-10-29", "2026-11-08", "2026-11-13", "2026-11-28", "2026-12-03"])
r = r[r.fecha.isin(full)]
def tramo(rio, kms):
    s = r[(r.rio == rio) & r.km.isin(kms)].groupby("fecha").G.mean()
    return s / s[s.index < "2026-11-20"].mean() - 1
sf, mp, ml = tramo("Río San Francisco", [2, 3, 4]), tramo("Río Mapocho", [4, 5, 6]), tramo("Río Molina", [8, 9, 10, 11])

fig, ax = plt.subplots(1, 3, figsize=(14, 3.8))
ee = e[e.nieve_valido_frac >= 0.5]
ax[0].plot(ee.fecha, ee.nieve_frac * 100, "o-", color="#2563eb")
for _, q in ee.iterrows():
    if q.nieve_valido_frac < 0.9: ax[0].annotate(f"{q.nieve_valido_frac:.0%} visible", (q.fecha, q.nieve_frac * 100), fontsize=7, xytext=(3, 4), textcoords="offset points")
ax[0].set_title("Cobertura nival cuenca alta (% píxeles despejados)", fontsize=9); ax[0].set_ylabel("%")
fe = e[e.faena_valido_frac >= 0.3]
ax[1].plot(fe.fecha, fe.agua_faena_mayor_ha, "s-", color="#0f766e")
ax[1].set_title("Mayor cuerpo de agua abierto en la faena (ha)", fontsize=9)
for s_, lab, c in [(sf, "San Francisco km 2–4", "#c2410c"), (mp, "Mapocho km 4–6 (Los Almendros)", "#7c2d12"), (ml, "Molina (control)", "#6b7280")]:
    ax[2].plot(s_.index, s_.values * 100, "o-", label=lab, color=c)
ax[2].axhline(0, color="k", lw=.5); ax[2].legend(fontsize=7)
ax[2].set_title("Reflectancia verde del cauce vs. línea base (%)", fontsize=9)
for a in ax:
    a.axvspan(pd.Timestamp("2026-11-25"), pd.Timestamp("2026-12-09"), color="#fca5a5", alpha=.25)
    a.axvspan(pd.Timestamp("2026-12-19"), pd.Timestamp("2026-12-21"), color="#fca5a5", alpha=.25)
    a.grid(alpha=.3); a.tick_params(axis="x", labelsize=7, rotation=30)
fig.suptitle("Sentinel-2 L2A, cuadrante 19HCD (franjas rojas: periodos de descarga declarada)", fontsize=10)
fig.tight_layout(); fig.savefig(f"{OUT}/satelite_resumen.png", dpi=150)
print(pd.DataFrame(dict(SF=sf, Mapocho=mp, Molina=ml)).round(3))
