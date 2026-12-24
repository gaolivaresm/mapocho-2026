"""Figura de validación: caudal diario observado en Rinconada de Maipú y Maipo en Cabimbao frente a los rangos del modelo.
Uso: python scripts/fig_validacion.py  -> results/modelo/validacion_caudales.png"""
import pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from rutas import DATA, RES
d = pd.read_csv(DATA / "dga" / "dga_aguas_abajo_horario.csv", parse_dates=["t"])
d = d[d.t < "2026-12-24"]; g = d.groupby(d.t.dt.date)
# rangos del modelo: Rinconada = Los Almendros + Arrayán + San Carlos + Zanjón + La Farfana; Cabimbao = Mapocho + Maipo
BANDS = {"Q_rinconada": [("modelo", 16, 32, .35)],
         "Q_cabimbao": [("supuesto inicial (v1)", 50, 125, .15), ("modelo corregido (v2)", 165, 225, .35)]}
fig, axs = plt.subplots(1, 2, figsize=(11, 4))
for ax, col, tit, ymax in zip(axs, ["Q_rinconada", "Q_cabimbao"], ["Mapocho en Rinconada de Maipú", "Maipo en Cabimbao"], [40, 250]):
    s = g[col].agg(["min", "mean", "max"]).dropna(); x = range(len(s))
    for lab, lo, hi, a in BANDS[col]:
        ax.axhspan(lo, hi, color="0.5", alpha=a, lw=0); ax.text(len(s) - .6, hi + ymax * .01, f"{lab} {lo}–{hi}", ha="right", va="bottom", fontsize=8, color="0.3")
    ax.vlines(x, s["min"], s["max"], color="#2f6f9f"); ax.plot(x, s["mean"], "o", color="#2f6f9f")
    ax.set_xticks(list(x)[::2]); ax.set_xticklabels([f"{d:%d-%m}" for d in s.index][::2], fontsize=8)
    ax.set_ylim(0, ymax); ax.set_title(tit, fontsize=10, loc="left"); ax.set_ylabel("m³/s"); ax.spines[["top", "right"]].set_visible(False)
fig.suptitle("Caudal diario observado (punto: media; línea: mín–máx horario) frente a los rangos del modelo, 15 al 23-12-2026", fontsize=9, x=0.01, ha="left")
fig.tight_layout(); fig.savefig(RES / "modelo" / "validacion_caudales.png", dpi=150); print("ok")
