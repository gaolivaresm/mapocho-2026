"""Genera report/resumen_ejecutivo.html (para imprimir a PDF con Chrome headless)."""
import csv, math, os
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rows = list(csv.DictReader(open(f"{B}/data/dga/dga_horario_2026.csv")))
rows = [r for r in rows if r["t"] >= "2026-12-02 14:00"]
f = lambda v: float(v) if v not in ("", "nan") else None
CE = [f(r["CE_max"]) for r in rows]; PH = [f(r["pH_min"]) for r in rows]

pulsos = [  # inicio_idx, fin_idx, etiqueta, declarado
 (0, 127, "Descarga continua", True), (160, 171, "9-12", True), (203, 213, "11-12 a.m.", False),
 (218, 223, "11-12 p.m.", True), (281, 291, "14-12", True), (401, 451, "19–21-12", True)]

def chart(W=720, H=250):
    L, R, n = 40, 8, len(CE)
    X = lambda i: L + i / (n - 1) * (W - L - R)
    y1 = lambda v: 10 + (1 - v / 2000) * 140
    y2 = lambda v: 172 + (1 - (v - 4) / 4.5) * 58
    g = []
    for a, b, _, dec in pulsos:
        g.append(f'<rect x="{X(a):.1f}" y="10" width="{max(2, X(b)-X(a)):.1f}" height="{y2(4)-10:.1f}" fill="{"#b3261e" if not dec else "#8a8a8a"}" opacity="{.16 if not dec else .12}"/>')
    for v in (0, 500, 1000, 1500, 2000):
        g.append(f'<line x1="{L}" x2="{W-R}" y1="{y1(v):.1f}" y2="{y1(v):.1f}" stroke="#e4e1da"/><text x="{L-5}" y="{y1(v)+3:.1f}" text-anchor="end">{v:,}'.replace(",", ".") + "</text>")
    g.append(f'<rect x="{L}" y="{y2(8.5):.1f}" width="{W-L-R}" height="{y2(5.5)-y2(8.5):.1f}" fill="#8a8a8a" opacity=".12"/>')
    for v in (4, 6, 8):
        g.append(f'<text x="{L-5}" y="{y2(v)+3:.1f}" text-anchor="end">{v}</text>')
    def line(arr, y, col):
        p, pen = [], False
        for i, v in enumerate(arr):
            if v is None: pen = False; continue
            p.append(("L" if pen else "M") + f"{X(i):.1f},{y(v):.1f}"); pen = True
        return f'<path d="{"".join(p)}" fill="none" stroke="{col}" stroke-width="1.1" stroke-linejoin="round"/>'
    g.append(line(CE, y1, "#1c1b19")); g.append(line(PH, y2, "#b3261e"))
    g.append(f'<text x="{L+4}" y="20" class="lab">Conductividad (µS/cm)</text><text x="{L+4}" y="{y2(8.5)-4:.1f}" class="lab">pH mínimo horario</text>')
    for d in range(3, 24, 2):
        i = (d - 2) * 24 - 14
        g.append(f'<text x="{X(i):.1f}" y="{H-4}" text-anchor="middle">{d:02d}-12</text>')
    return f'<svg viewBox="0 0 {W} {H}" class="chart">{"".join(g)}</svg>'

bal = [(r["fecha"][8:] + "-" + r["fecha"][5:7], int(r["declarado_L_s"]), int(r["deducido_L_s"]))
       for r in csv.DictReader(open(f"{B}/results/balance/balance_mn.csv")) if "2026-12-03" <= r["fecha"] <= "2026-12-06"]
def balbars(W=330, H=120):
    g, L = [], 42
    mx = 700
    bw = (W - L - 10) / len(bal)
    for k, (d, dec, inf) in enumerate(bal):
        x = L + k * bw
        for j, (v, col) in enumerate(((dec, "#1c1b19"), (inf, "#b3261e"))):
            h = v / mx * (H - 28)
            g.append(f'<rect x="{x+6+j*(bw/2-6):.1f}" y="{H-16-h:.1f}" width="{bw/2-8:.1f}" height="{h:.1f}" fill="{col}"/><text x="{x+6+j*(bw/2-6)+(bw/2-8)/2:.1f}" y="{H-19-h:.1f}" text-anchor="middle">{v}</text>')
        g.append(f'<text x="{x+bw/2:.1f}" y="{H-3}" text-anchor="middle">{d}</text>')
    g.append(f'<text x="0" y="12" class="lab">L/s</text>')
    return f'<svg viewBox="0 0 {W} {H}" class="chart">{"".join(g)}</svg>'

PU = list(csv.DictReader(open(f"{B}/results/balance/pulsos.csv")))
c1 = lambda v: v.replace(".", ",")
trs = "".join(f'<tr><td>{r["inicio"]} → {r["fin"]}</td><td class="n">{int(r["CE_pico"]):,}</td>'.replace(",", ".") + f'<td class="n">{c1(r["pH_min"])}</td><td class="n">{c1(r["Mn_dis_t_p10"])}–{c1(r["Mn_dis_t_p90"])}</td><td class="{"no" if r["descarga_en_balances"] == "no" else ""}">{r["descarga_en_balances"].capitalize()}</td></tr>' for r in PU)

import json
PR = json.load(open(f"{B}/results/modelo/pronostico.json"))
PP = PR["pts"]; PD = PR["days"]
nf = lambda v, d=1: f"{v:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")
f2 = lambda v: nf(v, 0 if v >= 10 else 1 if v >= 1 else 2)
fd = lambda d: "después del 21-01" if d.startswith(">") else d[8:10] + "-" + d[5:7]
SER = [("Estación Mapocho (Santiago)", "Santiago", "#1c1b19", ""), ("Talagante", "Talagante", "#b3261e", ""),
       ("San Pedro / Cabimbao", "Maipo en Cabimbao", "#2f6f9f", "")]
def fc_chart(W=720, H=205):
    L, R, T, Bt = 40, 110, 10, 24
    i0 = PD.index("2026-12-15"); days = PD[i0:]; n = len(days)
    X = lambda i: L + i / (n - 1) * (W - L - R)
    lo, hi = math.log10(0.05), math.log10(40)
    Y = lambda v: T + (1 - (math.log10(max(v, 0.05)) - lo) / (hi - lo)) * (H - T - Bt)
    g = []
    for v in (0.1, 0.2, 0.5, 1, 2, 5, 10, 20):
        g.append(f'<line x1="{L}" x2="{W-R}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="{"#b3261e" if v == 0.2 else "#e4e1da"}" {"stroke-dasharray=\"4 3\"" if v == 0.2 else ""}/><text x="{L-5}" y="{Y(v)+3:.1f}" text-anchor="end">{nf(v, 0 if v >= 1 else 1)}</text>')
    it = days.index("2026-12-29")
    g.append(f'<rect x="{X(it):.1f}" y="{T}" width="{W-R-X(it):.1f}" height="{H-T-Bt}" fill="#8a8a8a" opacity=".08"/><text x="{X(it)+4:.1f}" y="{T+10}">pronóstico →</text>')
    for name, lab, col, _ in SER:
        j = PR["pts"].index(name)
        p10 = [PR["p10"][i0+k][j] for k in range(n)]; p90 = [PR["p90"][i0+k][j] for k in range(n)]; p50 = [PR["p50"][i0+k][j] for k in range(n)]
        band = "M" + "L".join(f"{X(k):.1f},{Y(v):.1f}" for k, v in enumerate(p90)) + "L" + "L".join(f"{X(k):.1f},{Y(v):.1f}" for k, v in reversed(list(enumerate(p10)))) + "Z"
        g.append(f'<path d="{band}" fill="{col}" opacity=".13"/>')
        g.append(f'<path d="M' + "L".join(f"{X(k):.1f},{Y(v):.1f}" for k, v in enumerate(p50)) + f'" fill="none" stroke="{col}" stroke-width="1.4"/>')
        g.append(f'<text x="{W-R+5}" y="{Y(p50[-1])+(-9 if lab=="Santiago" else -6 if lab=="Talagante" else 10):.1f}" class="lab" style="fill:{col}">{lab}</text>')
    g.append(f'<text x="{X(it)+6:.1f}" y="{Y(0.2)-3:.1f}" style="fill:#b3261e">límite de riego 0,2</text>')
    for k, d in enumerate(days):
        if d[8:10] in ("15", "20", "25", "01", "10", "20") and (d[5:7] == "12" or d[8:10] in ("01", "10", "20")):
            g.append(f'<text x="{X(k):.1f}" y="{H-6}" text-anchor="middle">{d[8:10]}-{d[5:7]}</text>')
    g.append(f'<text x="{L+4}" y="{T+10}" class="lab">Mn disuelto (mg/L, escala log)</text>')
    return f'<svg viewBox="0 0 {W} {H}" class="chart">{"".join(g)}</svg>'
ARR = json.load(open(f"{B}/report/pron.json"))
ARRp = {q["n"]: q["arr"] for q in ARR["pts"]}
TP = [("Estación Mapocho (Santiago)", "Santiago centro"), ("Rinconada de Maipú (DGA)", "Rinconada de Maipú"), ("Talagante", "Talagante"),
      ("El Monte (La Patera)", "El Monte"), ("Confluencia Maipo", "Confluencia con el Maipo"), ("San Pedro / Cabimbao", "Maipo en Cabimbao"), ("Desembocadura (Llolleo–Santo Domingo)", "Desembocadura")]
iT, iJ = PD.index("2026-12-24"), PD.index("2026-12-31")
fctr = ""
for name, lab in TP:
    j = PP.index(name); a = ARRp[name]; bj = PR["retorno"][j]
    fctr += (f'<tr><td>{lab}</td><td>{a["llega"]}</td><td class="n">{f2(a["cpico"])}</td>'
             f'<td class="n">{f2(PR["p50"][iT][j])}</td><td class="n">{f2(PR["p50"][iJ][j])}</td><td>{fd(bj[1])} <span class="cap">({fd(bj[0])} a {fd(bj[2])})</span></td></tr>')
BUD = PR["bud"]; BED = PR["bed23_tot"]

html = f"""<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><title>Resumen ejecutivo — Derrame Los Bronces–Mapocho</title>
<style>
@page {{ size: A4; margin: 14mm 16mm 11mm; }}
* {{ box-sizing: border-box; }}
body {{ font-family: "DejaVu Serif", Georgia, serif; color: #1c1b19; font-size: 9.6pt; line-height: 1.42; margin: 0; }}
.sans, h2, .kpi .l, .kick, table, .cap, svg text {{ font-family: "DejaVu Sans", Helvetica, Arial, sans-serif; }}
.kick {{ font-size: 7.8pt; color: #6b6760; letter-spacing: .02em; }}
h1 {{ font-size: 20pt; line-height: 1.12; margin: 4px 0 8px; font-weight: 700; }}
h2 {{ font-size: 10.5pt; margin: 12px 0 5px; padding-top: 6px; border-top: 1px solid #1c1b19; }}
p {{ margin: 0 0 6px; }}
.lead {{ font-size: 10.6pt; }}
.kpis {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; margin: 10px 0 4px; border-top: 2px solid #1c1b19; padding-top: 7px; }}
.kpi .v {{ font-size: 15pt; font-weight: 700; }}
.kpi .v.r {{ color: #b3261e; }}
.kpi .l {{ font-size: 7.4pt; color: #6b6760; line-height: 1.3; }}
ul {{ margin: 0 0 6px; padding-left: 15px; }} li {{ margin-bottom: 3.5px; }}
.two {{ display: grid; grid-template-columns: 1fr 1fr; gap: 14px; }}
.imgs {{ display: grid; grid-template-columns: 1fr 1fr; gap: 6px; }}
.imgs img {{ width: 100%; display: block; }}
.cap {{ font-size: 7.2pt; color: #6b6760; line-height: 1.35; margin-top: 3px; }}
.chart {{ width: 100%; display: block; }}
svg text {{ font-size: 8px; fill: #6b6760; }} svg text.lab {{ fill: #1c1b19; font-size: 8.5px; }}
table {{ width: 100%; border-collapse: collapse; font-size: 7.9pt; margin-top: 4px; }}
th {{ text-align: left; font-weight: 600; border-bottom: 1px solid #1c1b19; padding: 3px 4px; }}
td {{ border-bottom: 1px solid #e4e1da; padding: 2px 4px; }}
td.n {{ text-align: right; font-variant-numeric: tabular-nums; }}
td.no {{ color: #b3261e; font-weight: 700; }}
.box {{ background: #f4f2ed; padding: 7px 9px; font-size: 8.6pt; }}
.brk {{ break-before: page; }}
.foot {{ font-size: 7pt; color: #6b6760; margin-top: 8px; border-top: 1px solid #e4e1da; padding-top: 4px; }}
.lg i {{ display: inline-block; width: 9px; height: 9px; margin: 0 3px -1px 8px; }}
</style></head><body>

<div class="kick">RESUMEN EJECUTIVO · Derrame minero de Los Bronces en el río Mapocho · versión 2.1, 29 de diciembre de 2026 · datos al 29 de diciembre · estimación preliminar</div>
<h1>Unos 0,35 millones de m³ de solución minera y 240–300 t de manganeso disuelto llegaron al Mapocho entre el 25 de noviembre y el 21 de diciembre</h1>
<p class="lead">Anglo American Sur descargó solución ácida y "neutralizada" de Los Bronces al estero San Francisco en tres episodios. Esta versión usa solo documentos originales: los balances y las muestras que la empresa entregó a la SMA, y el laboratorio y las estaciones de la DGA. Esos datos muestran dos descargas que los balances no registran: una entre el 26 y el 27-11, y otra en la madrugada del 11-12. Con los datos al 29-12, el Mapocho alto volvería a su nivel previo de manganeso hacia el 2 de enero (27-12 a 7-01); la filtración desde los diques puede atrasarlo hasta una semana.</p>

<div class="kpis">
 <div class="kpi"><div class="v">340 mil m³</div><div class="l">volumen declarado, 27-11 a 20-12, más 6.500–8.500 m³ del rebalse del 25-11</div></div>
 <div class="kpi"><div class="v">243–297 t</div><div class="l">manganeso disuelto que pasó por Los Almendros sobre el nivel previo; con partículas, del orden de 340 t</div></div>
 <div class="kpi"><div class="v r">48 mg/L</div><div class="l">Mn disuelto cerca de San Enrique el 19-12 (SMA); el límite de riego es 0,2 mg/L</div></div>
 <div class="kpi"><div class="v r">2 descargas</div><div class="l">sin registro en los balances de la empresa (26 a 27-11 y madrugada del 11-12)</div></div>
</div>

<h2>Hallazgos principales</h2>
<ul>
<li><b>El río llevó menos manganeso que el que se obtiene de lo declarado.</b> Entre el 27-11 y el 7-12, el volumen declarado por la concentración del efluente da 211–351 t; por Los Almendros pasaron unas 181 t (160–203). Puede haber manganeso que precipitó, un efluente menos concentrado o un caudal real menor. No hay señal de subdeclaración en esos días.</li>
 <li><b>Dos descargas no figuran en los balances.</b> Entre el 26 y el 27-11, la conductividad bajo la faena subió de 1.490 a 2.910 µS/cm mientras los balances registran 0 L/s; una parte podría ser cola del rebalse del 25-11. El 11-12, de 01:00 a 11:00, la conductividad en Los Almendros llegó a 637 µS/cm sobre una base de ~260.</li>
 <li><b>La liberación del 19 al 20-12 fue el episodio más ácido.</b> Llegó a Los Almendros entre las 07:00 y las 08:00 del 19-12 y el pH bajó hasta 4,2. La empresa declaró 78 mil m³. Los datos del río son compatibles con el término que informó, las 23:50 del 20-12.</li>
 <li><b>El río siguió trayendo manganeso entre pulsos.</b> Del 10 al 18-12 el agua mezclada traía 0,9–1,3 mg/L con conductividad y pH normales. Puede venir del lecho o de filtraciones pequeñas; los datos no permiten separarlos.</li>
 <li><b>Los satélites solo dan indicios.</b> La nieve de la cuenca alta bajó de 74 % a ~49 % entre fines de octubre y principios de diciembre, lo que explica la sobrecarga de agua que alegó la empresa. Dos lagunas de la faena duplicaron su superficie (A: 6,7 → 12,5 ha; B: 4,2 → 10,2 ha), y el cauce del San Francisco y del Mapocho cambió de color más que el del río Molina, usado como control.</li>
</ul>

<div class="two" style="margin-top:8px">
 <div>
  <div class="imgs"><img src="img/faena_2026-10-29.jpg"><img src="img/faena_2026-11-28.jpg"></div>
  <div class="cap">Faena Los Bronces, Sentinel-2 en color natural: 29-10 (izq.) y 28-11-2026 (der.). En la segunda imagen las lagunas de la faena ocupan casi el doble de superficie. ESA Copernicus, vía Element84 Earth Search.</div>
 </div>
 <div>
  <div class="sans" style="font-size:8.6pt;font-weight:600;margin-bottom:2px">Descarga declarada y deducida del río, 3 al 6-12</div>
  {balbars()}
  <div class="cap"><span class="lg"><i style="background:#1c1b19;margin-left:0"></i>declarada (SMA)<i style="background:#b3261e"></i>deducida del Mn en Los Almendros (valor central)</span>. Declarada: media de cada día. Deducida = masa diaria de Mn / Mn del efluente (1.000 mg/L).</div>
 </div>
</div>

<div class="brk"></div>
<h2 style="margin-top:0">La estación DGA de Los Almendros, hora a hora (2 al 23-12)</h2>
{chart()}
<div class="cap">Máximo horario de conductividad específica (negro) y pH mínimo horario (rojo). La banda gris es el rango de pH apto para riego (NCh 1333, 5,5–9). En rojo, el pulso sin descarga en los balances; en gris, los que sí la tienen. DGA, estación 05722002-3; valores instantáneos provisorios bajados el 23-12-2026.</div>
<table><thead><tr><th>Pulso en Los Almendros</th><th style="text-align:right">Pico (µS/cm)</th><th style="text-align:right">pH mín.</th><th style="text-align:right">Mn disuelto (t)</th><th>¿Hay descarga en los balances?</th></tr></thead><tbody>{trs}</tbody></table>

<div class="two">
 <div>
  <h2>Cronología oficial</h2>
  <ul>
   <li><b>25-11</b>: rebalse de 6.500–8.500 m³ de solución ácida (PLS, pH 2–3) al estero San Francisco.</li>
   <li><b>27-11 a 07-12</b>: descarga "neutralizada" continua, con medias diarias de hasta 648 L/s. Efluente del 03-12: Mn 1.371, Cu 602 y Cd 1,27 mg/L.</li>
   <li><b>02-12</b>: medidas provisionales de la SMA (MP-016).</li>
   <li><b>11 al 18-12</b>: rebalses y filtraciones de 10–50 L/s por horas, según los balances; la SMA detecta una descarga no informada el 11-12.</li>
   <li><b>17-12</b>: formulación de cargos D-310-2026, con una infracción gravísima, una grave y una leve.</li>
   <li><b>19–20-12</b>: liberación de solución ácida: 340 L/s según la SMA, 608 L/s según el balance posterior de la empresa. MP-018: el Tribunal autoriza paralizar la faena 10 días. La DGA ordena cerrar las bocatomas.</li>
  </ul>
 </div>
 <div>
  <h2>Qué tan firmes son las cifras</h2>
  <p><b>Firmes:</b> las muestras de laboratorio de la SMA y la DGA. Los datos en tiempo real de la DGA son provisorios.</p>
  <p><b>Declaradas, no medidas:</b> los caudales de descarga. La empresa los calcula por diferencia en el balance de la planta.</p>
  <p><b>Estimadas:</b> la masa de manganeso. La relación entre Mn y conductividad usa 46 muestras, solo 10 en agua ya mezclada.</p>
  <div class="box"><b>Falta para cerrar el balance:</b> el informe de fiscalización DFZ-2026-3207 completo, los registros de caudal de la planta cada 5 minutos, los laboratorios de la Seremi de Salud y más mediciones de Mn aguas abajo de Santiago.</div>
 </div>
</div>

<div class="brk"></div>
<h2 style="margin-top:0">Pronóstico: el Mapocho alto volvería a su nivel previo hacia el 2 de enero; la filtración desde los diques puede atrasarlo una semana</h2>
<p>Modelo de transporte 1D del manganeso disuelto por 181 km, de Los Almendros a la desembocadura del Maipo, con depósito y liberación desde el lecho y pérdida de Mn disuelto. Se corrieron {PR["n_previo"]} simulaciones con parámetros inciertos, cada una con un peso según su ajuste a 10 muestras DGA del 18 al 22-12. Desde el 23-12 la entrada es el Mn de Aguas Andinas en San Enrique; el caudal futuro sale del deshielo. El fin del episodio es la vuelta a menos de 0,1 mg/L sobre el nivel previo (0,20–0,35 mg/L en Los Almendros).</p>
{fc_chart()}
<div class="cap">Media diaria de Mn: mediana (línea) y rango del 10 % al 90 % de las simulaciones (banda). Incluye el Mn previo. Hasta el 29-12 es reconstrucción con datos observados en Los Almendros; después, pronóstico. La línea punteada es el límite de riego (NCh 1333, 0,2 mg/L).</div>
<table><thead><tr><th>Punto</th><th>Llegada del pulso del 19-12</th><th style="text-align:right">Pico (mg/L)</th><th style="text-align:right">24-12 (mg/L)</th><th style="text-align:right">31-12 (mg/L)</th><th>Vuelve a su nivel previo (+0,1) desde (10–90 %)</th></tr></thead><tbody>{fctr}</tbody></table>
<div class="two">
 <div>
  <h2>Dónde quedó el manganeso</h2>
  <ul>
   <li><b>Al mar: unas {nf(BUD["mar"][1],0)} t</b> ({nf(BUD["mar"][0],0)}–{nf(BUD["mar"][2],0)}) de las {nf(BUD["entrada"][1],0)} t que habrían pasado por Los Almendros al 21-01.</li>
   <li><b>A los canales de riego: unas {nf(BUD["canales"][1]+1e-6,0)} t</b> ({nf(BUD["canales"][0],0)}–{nf(BUD["canales"][2],0)}) antes del cierre de las 19 bocatomas el 19-12, si sacaban 3–10 m³/s.</li>
   <li><b>En el lecho al 23-12: unas {nf(BED[1],0)} t</b> ({nf(BED[0],0)}–{nf(BED[2],0)}) que pueden volver al agua; otras {nf(BUD["perm"][1],0)} t quedarían fijadas. La cifra fijada depende de la pérdida calibrada con 10 muestras y es la más incierta.</li>
  </ul>
  <div class="box"><b>Recomendación:</b> medir Mn total en los canales antes de reabrir bocatomas (en el valle domina el Mn en partículas). Lo que más acotaría el pronóstico: analizar la filtración de los diques y medir Mn disuelto en Los Almendros cada 2–3 días.</div>
 </div>
 <div>
  <h2>Contraste con mediciones</h2>
  <p><b>Caudal:</b> en Rinconada de Maipú la DGA midió 26,6 m³/s de media y el modelo da ~26.</p>
  <p><b>Mn en Hualtatas, 17-12, y Los Almendros, 19-12:</b> medido 0,68 y 32,4 mg/L; modelo 0,72 y 31.</p>
  <p><b>Muestras DGA del 18 al 22-12 (usadas en el peso):</b> el modelo queda 1,5–3 veces alto antes de El Monte y algo bajo en el Maipo (Cabimbao 22-12: 0,45 medido, 0,29 modelo).</p>
    <p><b>Maipo, 20-12:</b> la PUCV midió 0,51–1,08 mg/L de Mn total; la DGA, 0,04 disuelto en Cabimbao; el modelo da 0,05–0,19 disuelto. La recuperación del Maipo vale solo para el disuelto.</p>
  <p><b>Límites:</b> aportes de plantas y canales supuestos; no se simulan pH, cobre ni Mn en partículas. En el canal Las Mercedes (7-12) el modelo da 1,3 frente a 5,74 medido.</p>
 </div>
</div>

<div class="foot">Fuentes: SMA (SNIFA D-310-2026, MP-016, MP-018), DGA (red hidrométrica en tiempo real, estaciones 05722002-3, 05721016-8, 05722001-5, 05737029-7 y 05748001-7; Laboratorio Ambiental), Minería Transparente y Snowdata (serie de 30 minutos de la DGA; derretimiento SWEET), Aguas Andinas vía Reporte Mapocho (gob.cl), ESA Copernicus Sentinel-2 L2A, OpenStreetMap. Informe interactivo: gaolivaresm.github.io/mapocho-2026 · datos, código y método: github.com/gaolivaresm/mapocho-2026. Estimación independiente, no oficial.</div>
</body></html>"""
open(f"{B}/report/resumen_ejecutivo.html", "w").write(html)
print("ok")
