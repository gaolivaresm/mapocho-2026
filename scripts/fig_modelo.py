"""Figura técnica del modelo de transporte (resumen para difusión).
(a) condición de borde en Los Almendros, (b) diagrama espacio-tiempo de Mn disuelto,
(c) perfiles longitudinales.  Uso: python scripts/fig_modelo.py -> results/modelo/ y report/img/fig_modelo.png"""
import json
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, matplotlib.dates as mdates, matplotlib.patheffects as pe
from matplotlib.colors import LogNorm
from rutas import RES, REPORT

R = json.load(open(RES / "modelo" / "pronostico.json"))
KM = np.array([p["km"] for p in json.load(open(REPORT / "pron.json"))["pts"]])
LIM, KCONF = 0.2, 92.6
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.titlesize": 10.5, "axes.titleweight": "bold", "axes.titlelocation": "left"})
fig = plt.figure(figsize=(8, 9), dpi=150)
gs = fig.add_gridspec(3, 1, height_ratios=[0.8, 1.35, 1.0], hspace=0.62, left=0.1, right=0.84, top=0.88, bottom=0.135)
fig.text(0.1, 0.965, "Transporte 1D de Mn disuelto, Mapocho–Maipo (181 km hasta el mar)", fontsize=13, weight="bold")
fig.text(0.1, 0.94, f"Mediana de {R['n_previo']} simulaciones con peso por 10 muestras DGA · filtración incierta · datos al 29-12 · v{R['version']}",
         fontsize=9, color="0.3")
fig.text(0.1, 0.918, "Bandas: percentiles 10–90 · línea punteada: límite de riego NCh 1333 (0,2 mg/L)", fontsize=9.5, color="0.3")
t24 = pd.Timestamp("2026-12-29 07:00")

# (a) condición de borde
ax = fig.add_subplot(gs[0])
d = pd.to_datetime(R["days"]); j = 0
p50, p10, p90 = (np.array(R[k])[:, j] for k in ("p50", "p10", "p90"))
ax.fill_between(d, p10, p90, color="#9db8cf", lw=0); ax.plot(d, p50, color="#1f4e79", lw=1.6)
ax.axhline(LIM, ls=":", color="k", lw=1); ax.axvline(t24, color="0.4", lw=0.8)
ax.text(t24, 150, "  pronóstico →", fontsize=8, color="0.35", va="top")
ax.text(t24, 150, "reconstrucción con mediciones  ", fontsize=8, color="0.35", va="top", ha="right")
ax.set_yscale("log"); ax.set_ylim(0.05, 200); ax.set_ylabel("Mn (mg/L)"); ax.set_yticks([0.1, 1, 10, 100]); ax.set_yticklabels(["0,1", "1", "10", "100"])
ax.set_title("(a) Condición de entrada en Los Almendros, km 0 (media diaria)")
ax.xaxis.set_major_formatter(mdates.DateFormatter("%d-%m")); ax.set_xlim(d[0], d[-1])

# (b) espacio-tiempo
ax = fig.add_subplot(gs[1])
H = pd.to_datetime(R["hours"], format="%Y-%m-%d %H"); C = np.clip(np.array(R["h50"]), 1e-3, None)  # pts x horas
yk = np.linspace(0, KM.max(), 362)
Ci = np.exp(np.array([np.interp(yk, KM, np.log(C[:, h])) for h in range(C.shape[1])]).T)
m = ax.pcolormesh(H, yk, Ci, norm=LogNorm(0.05, 30), cmap="magma_r", shading="auto", rasterized=True)
ax.contour(H, yk, Ci, levels=[LIM], colors="#2b8cbe", linewidths=1.4)
ax.axhline(KCONF, color="0.25", ls="--", lw=0.9)
for k, n in [(0, "Los Almendros"), (24.6, "Santiago"), (54.8, "Rinconada"), (81.6, "Talagante"), (KCONF, "conf. Maipo"), (143.1, "Cabimbao"), (180.6, "mar")]:
    ax.text(H[0] + pd.Timedelta("4h"), min(max(k, 4), 176), n, fontsize=8, va="center", color="w", weight="bold",
            path_effects=[pe.withStroke(linewidth=2.2, foreground="k")])
ax.invert_yaxis(); ax.set_ylabel("distancia aguas abajo (km)")
ax.xaxis.set_major_formatter(mdates.DateFormatter("%d-%m")); ax.axvline(t24, color="0.4", lw=0.8)
ax.set_title("(b) Diagrama espacio-tiempo, mediana horaria (contorno azul: 0,2 mg/L)")
cax = fig.add_axes([0.095, 0.455, 0.32, 0.012])
cb = fig.colorbar(m, cax=cax, orientation="vertical"); cb.set_ticks([0.05, 0.2, 1, 5, 30]); cb.set_ticklabels(["0,05", "0,2", "1", "5", "30"])
cb.ax.tick_params(labelsize=8); cax.set_title("Mn\n(mg/L)", fontsize=8, loc="left", fontweight="normal")
# la barra va bajo el panel (b): se ajusta su posición tras el layout
pos = ax.get_position(); cax.set_position([pos.x1 + 0.02, pos.y0, 0.014, pos.height * 0.62]); cb.ax.yaxis.set_ticks_position("right")

# (c) perfiles
ax = fig.add_subplot(gs[2]); X = np.array(R["X"])
cols = {"2026-12-20": "#7f0000", "2026-12-21": "#d7301f", "2026-12-24": "#f08a24", "2026-12-31": "#6a51a3", "2027-01-10": "#2b8cbe"}
for k, c in cols.items():
    i = R["prof_days"].index(k)
    if k == "2026-12-24": ax.fill_between(X, R["prof10"][i], R["prof90"][i], color=c, alpha=0.18, lw=0)
    ax.plot(X, R["prof50"][i], color=c, lw=1.5, label=pd.Timestamp(k).strftime("%d-%m-%y"))
ax.axhline(LIM, ls=":", color="k", lw=1); ax.axvline(KCONF, color="0.25", ls="--", lw=0.9)
ax.text(KCONF - 1.5, 0.055, "confluencia Maipo (~200 m³/s) →", fontsize=8, va="bottom", ha="right")
ax.set_yscale("log"); ax.set_ylim(0.05, 40); ax.set_xlim(0, 181); ax.set_yticks([0.1, 1, 10]); ax.set_yticklabels(["0,1", "1", "10"])
ax.set_xlabel("distancia aguas abajo de Los Almendros (km)"); ax.set_ylabel("Mn (mg/L)")
ax.legend(fontsize=8, title_fontsize=8, frameon=False, ncol=3, loc="upper right")
ax.set_title("(c) Perfiles longitudinales a las 12:00 (banda p10–p90 para el 24-12)")

fig.text(0.1, 0.022, "Modelo: advección–dispersión 1D en volúmenes finitos (Δx = 500 m, Δt = 120 s, esquema upwind) con intercambio\n"
         "con el lecho (k_s, τ_r, f_perm) y pérdida de Mn disuelto de primer orden (k_ox). Entrada: muestras SMA hasta el 2-12,\n"
         "CE horaria DGA hasta el 23-12 y Mn en San Enrique (Aguas Andinas) hasta el 29-12. Caudal futuro desde el deshielo (Snowdata).\n"
         "Preliminar, no oficial · datos y código: github.com/gaolivaresm/mapocho-2026 · G. A. Olivares (PUCV)", fontsize=7.8, color="0.3", linespacing=1.45)
for d in (RES / "modelo", REPORT / "img"): fig.savefig(d / "fig_modelo.png", dpi=150)
print("ok")
