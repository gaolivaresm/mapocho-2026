"""Balance de Mn: descarga declarada vs descarga inferida desde el Mn medido en el Mapocho (Los Almendros).
Q_eff_inferido = Q_rio * (C_rio - C_fondo) / C_eff    (Mn ~conservativo a pH<6, tiempo de viaje < 1 d)
Uso: python balance.py OUTDIR
"""
import sys, os, numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)

# Mn disuelto en el Mapocho (mg/L): fecha, valor, punto, fuente
mn = pd.DataFrame([
    ("2026-12-01 12:00", 7.012, "bocatoma San Enrique", "SMA (FdC D-310)"),
    ("2026-12-03 11:22", 15.13, "Los Almendros", "Anglo/CEA vía BioBio"),
    ("2026-12-04 12:00", 27.62, "Los Almendros", "Interferencia"),
    ("2026-12-05 12:00", 36.35, "Los Almendros", "Interferencia"),
    ("2026-12-06 12:00", 29.88, "Los Almendros", "BioBio/T13"),
    ("2026-12-10 12:00", 3.17, "Los Almendros", "T13"),
    ("2026-12-13 12:00", 4.07, "Los Almendros", "Wikipedia"),
    ("2026-12-14 12:00", 10.86, "Los Almendros", "Wikipedia"),
    ("2026-12-19 09:00", 27.52, "Mapocho (punto no indicado)", "Gobernador RM, no confirmado"),
], columns=["t", "Mn", "punto", "fuente"])
mn["t"] = pd.to_datetime(mn.t)

# Caudal Mapocho en Los Almendros (m3/s). DGA: nov-2026 media 21,2. Dic estimado = nov × (0,61–1,30; mediana 0,84)
Q_RIO = {"bajo": 13.0, "central": 18.0, "alto": 24.0}
C_FONDO = 0.2           # Mn de fondo en Los Almendros (SF 0,74 antes del evento × ~30 % del caudal)
C_EFF = {"bajo": 995.0, "central": 1180.0, "alto": 1371.0}   # Mn del efluente 03-12 (entrada/salida neutralización)

# descarga declarada (L/s), escalones
decl = pd.DataFrame([
    ("2026-11-27 22:00", 150), ("2026-12-02 17:00", 500), ("2026-12-03 00:00", 596),
    ("2026-12-04 00:00", 648), ("2026-12-05 00:00", 648), ("2026-12-06 00:00", 584),
    ("2026-12-07 00:00", 300), ("2026-12-08 00:00", 50), ("2026-12-09 11:00", 0),
    ("2026-12-19 00:00", 342), ("2026-12-20 00:00", 56), ("2026-12-20 23:51", 0),
], columns=["t", "Ls"]); decl["t"] = pd.to_datetime(decl.t)
grid = pd.date_range("2026-11-25", "2026-12-23", freq="1h")
dq = decl.set_index("t").Ls.reindex(grid.union(decl.t)).ffill().fillna(0).reindex(grid)
vol_decl = (dq / 1000 * 3600).sum()

rows = []
for _, r in mn.iterrows():
    rec = dict(fecha=r.t.strftime("%Y-%m-%d"), punto=r.punto, Mn=r.Mn, fuente=r.fuente,
               decl_Ls=float(dq.asof(r.t)))
    for k in ["bajo", "central", "alto"]:
        load = Q_RIO[k] * (r.Mn - C_FONDO)                  # g/s
        rec[f"carga_gs_{k}"] = load
    rec["inf_Ls_min"] = Q_RIO["bajo"] * (r.Mn - C_FONDO) / C_EFF["alto"] * 1000
    rec["inf_Ls_central"] = Q_RIO["central"] * (r.Mn - C_FONDO) / C_EFF["central"] * 1000
    rec["inf_Ls_max"] = Q_RIO["alto"] * (r.Mn - C_FONDO) / C_EFF["bajo"] * 1000
    rows.append(rec)
tab = pd.DataFrame(rows).round(1)
tab.to_csv(f"{OUT}/balance_mn.csv", index=False)

# masa de Mn que pasó por Los Almendros 01→14-12 (interpolación lineal entre muestras; solo serie Los Almendros + San Enrique)
s = mn[mn.t <= "2026-12-14 23:59"].set_index("t").Mn
h = pd.date_range(s.index.min(), s.index.max(), freq="1h")
si = s.reindex(h.union(s.index)).interpolate("time").reindex(h)
masa = {k: ((si - C_FONDO).clip(lower=0) * Q_RIO[k] * 3600).sum() / 1e6 for k in Q_RIO}   # t
# masa desde volúmenes declarados
vols = {"ep1_25nov_m3": (6500, 8500), "decl_total_m3": vol_decl}
masa_decl = {k: vol_decl * C_EFF[k] / 1e6 for k in C_EFF}

with open(f"{OUT}/balance_resumen.txt", "w") as f:
    f.write(tab.to_string(index=False) + "\n\n")
    f.write(f"Volumen declarado integrado (27-11 → 20-12, sin ep. 25-11): {vol_decl:,.0f} m3\n")
    f.write("Mn implícito en ese volumen (t): " + ", ".join(f"{k} {v:,.0f}" for k, v in masa_decl.items()) + "\n")
    f.write("Mn que pasó por Los Almendros 01→14-12 según muestras (t): " +
            ", ".join(f"Q {k} {v:,.0f}" for k, v in masa.items()) + "\n")
print(open(f"{OUT}/balance_resumen.txt").read())

fig, ax = plt.subplots(figsize=(10, 4.2))
ax.step(dq.index, dq.values, where="post", color="#444", lw=1.6, label="Descarga declarada (Anglo/SMA)")
ax.errorbar(mn.t, tab.inf_Ls_central, yerr=[tab.inf_Ls_central - tab.inf_Ls_min, tab.inf_Ls_max - tab.inf_Ls_central],
            fmt="o", color="#c2410c", capsize=3, label="Descarga inferida desde Mn en el Mapocho")
for _, r in mn.iterrows():
    if "no confirmado" in r.fuente:
        ax.annotate("no confirmado", (r.t, tab.loc[_, "inf_Ls_central"]), xytext=(5, 8), textcoords="offset points", fontsize=8, color="#c2410c")
ax.set_ylabel("L/s"); ax.set_xlim(pd.Timestamp("2026-11-25"), pd.Timestamp("2026-12-22"))
ax.set_title("Descarga al estero San Francisco: declarada vs inferida (Q_rio 13–24 m³/s, Mn efluente 995–1.371 mg/L)", fontsize=10)
ax.grid(alpha=.3); ax.legend(fontsize=8, loc="upper right"); fig.autofmt_xdate(); fig.tight_layout()
fig.savefig(f"{OUT}/balance_descarga.png", dpi=150)
