# Derrame minero Los Bronces → Mapocho (2026): balance de masa y pronóstico abierto

Estimación independiente, reproducible y abierta a revisión del vertido de solución minera de la faena Los Bronces (Anglo American Sur) al estero San Francisco y al río Mapocho entre el 25-11 y el 21-12-2026, con documentos y datos públicos de la SMA, la DGA, Sentinel-2 y OpenStreetMap.

> **Estado:** versión 2.0.1 (26-12-2026), preliminar, con datos al 23-12-2026. Corrige resultados de la versión 1: ver [CHANGELOG.md](CHANGELOG.md). No es una cifra oficial. Los datos de la DGA son provisorios. Buscamos revisión crítica: ver [CONTRIBUTING.md](CONTRIBUTING.md).

*English summary below.*

## Resultados principales

| Resultado | Valor | Cómo |
| --- | --- | --- |
| Volumen declarado, 27-11 a 20-12 | 340 mil m³, más 6.500–8.500 m³ del rebalse del 25-11 | Balances del titular ante la SMA |
| Mn disuelto que pasó por Los Almendros, sobre el nivel previo | 271 t (244–298) | Muestras SMA y DGA + conductividad horaria DGA |
| Mn total, con partículas | del orden de 340 t | Razón total/disuelto de las muestras |
| Descargas que los balances no registran | 2 (26 a 27-11 y madrugada del 11-12) | Muestras SMA y conductividad DGA |
| Mapocho de vuelta a su nivel previo (+0,1 mg/L de Mn) | mediados de enero de 2027 | Modelo 1D de transporte, 800 simulaciones |
| Maipo de vuelta a su nivel previo (+0,1 mg/L de Mn) | 23 a 24-12-2026, solo Mn disuelto y con un nivel previo supuesto | Mismo modelo, con caudal medido en Cabimbao |

Los rangos entre paréntesis son percentiles 10–90 de las simulaciones. Dependen de los rangos supuestos para cada parámetro.

El método completo, con ecuaciones, parámetros e incertidumbres, está en [docs/metodo.md](docs/metodo.md).

## Contenido

```
data/
  dga/        series DGA en tiempo real (Los Almendros, San Francisco, Arrayán, Rinconada, Cabimbao)
  cr2/        caudales diarios históricos (CR2 / CAMELS-CL)
  sma/        caudales declarados en los balances (MP-016-2026) y lista de documentos con SHA-256
  muestras/   laboratorio SMA y DGA (se usa), Maipo CAC-PUCV (contraste) y citas de prensa (contexto)
  osm/        cauces de OpenStreetMap (Overpass)
scripts/      todo el cálculo (Python)
results/      salidas derivadas: balance, satélite, modelo
report/       informe interactivo (index.html) y resumen ejecutivo en PDF
docs/         método, notas de trabajo, cómo bajar datos DGA
tools/        script de navegador para exportar tablas del portal DGA
work/         intermedios pesados (no versionados)
```

## Cómo reproducir

Requiere conda o mamba.

```bash
conda env create -f environment.yml
conda activate mapocho2026
```

Pasos, desde la raíz del repositorio:

| Paso | Comando | Tiempo aprox. | Salida |
| --- | --- | --- | --- |
| 1. Cauce encadenado (OSM) | `python scripts/cadena.py` | segundos | `results/modelo/cadena.json` |
| 2. Modelo Monte Carlo | `python scripts/modelo.py 800` | ~2 min con 2 núcleos | `work/mc.pkl` |
| 3. Resúmenes y contraste con mediciones | `python scripts/analiza.py` | segundos | `results/modelo/pronostico.json`, `contraste_*.csv` |
| 4. Balance de Mn y pulsos | `python scripts/balance.py` | segundos | `results/balance/` |
| 5. Sensibilidad | `python scripts/sens.py` | segundos | `results/modelo/sensibilidad.csv` |
| 6. Datos del informe y arribos | `python scripts/build_pron.py` | segundos | `report/pron.json`, `results/modelo/arribo_1912.json` |
| 7. Figuras | `python scripts/fig_validacion.py` y `python scripts/fig_modelo.py` | segundos | `results/modelo/`, `report/img/fig_modelo.png` |
| 8. Sentinel-2 (opcional) | `python scripts/proc_s2.py work/s2` y `python scripts/figs.py work/s2` | ~30 min, ~4 GB de descarga | `work/s2/` (copiar CSV y PNG a `results/satelite/`) |
| 9. Vistas del informe (opcional) | `python scripts/vistas.py work/s2 report/img` y `python scripts/base_cuenca.py` | ~10 min | `report/img/` |
| 10. Resumen PDF | `python scripts/resumen_pdf.py` y luego imprimir `report/resumen_ejecutivo.html` a PDF | segundos | `report/` |

El modelo usa una semilla por simulación (0 a n−1), así que los resultados son reproducibles exactamente.

**Informe en línea:** <https://gaolivaresm.github.io/mapocho-2026/> (rama `gh-pages`; para actualizarla tras cambiar `report/`: `git push -f origin $(git subtree split --prefix report):refs/heads/gh-pages`, desde la carpeta del repositorio).

Para ver el informe interactivo, sírvelo por HTTP en local (carga `geo.json` y `pron.json`):

```bash
python -m http.server -d report 8000
```

## Datos de la DGA

El portal de la DGA no permite descarga automatizada y exige captcha. Cada serie se bajó a mano desde un navegador. Para actualizarlas o agregar estaciones, ver [docs/descarga_dga.md](docs/descarga_dga.md).

## Limitaciones principales

- Los caudales de descarga son los que declaró la empresa. Los calcula por diferencia en el balance de la planta; no los mide.
- La relación entre Mn y conductividad usa 46 muestras, pero solo 10 en agua ya mezclada. Antes del 2-12 la estación no tiene conductividad y se usan muestras tomadas aguas arriba.
- El modelo no reproduce la muestra del canal Las Mercedes del 7-12: la DGA midió 5,74 mg/L y el modelo da 2,3 (1,5–4,2). Los horarios de llegada aguas abajo de Santiago tienen esa incertidumbre.
- En el Maipo cerca del mar, el CAC-PUCV midió 0,51–1,08 mg/L de Mn total el 20-12, y el modelo da 0,11–0,29 mg/L de Mn disuelto a las 12:00. No son comparables directamente, pero el nivel previo del Maipo (~0,05 mg/L) es un supuesto que estas muestras no respaldan.
- La fecha de retorno depende sobre todo de qué tan rápido se agota el Mn que sigue entrando por Los Almendros, que es un supuesto.
- El modelo transporta solo Mn disuelto: no simula pH, cobre ni precipitación química.
- Aportes de plantas de tratamiento y extracción de canales son supuestos.
- Las imágenes satelitales son indicios cualitativos y no entran en el balance de masa.

Lista completa en [docs/metodo.md](docs/metodo.md#incertidumbres-y-supuestos).

## Comunicación a las autoridades

Antes de difundir el trabajo, se entregó a las autoridades por canales formales, como aporte técnico:

| Fecha | Institución | Canal | Contenido |
| --- | --- | --- | --- |
| 24-12-2026 | Superintendencia del Medio Ambiente | Correo a la Oficina de Partes, ref. expediente D-310-2026 | Masa de Mn estimada, pulsos sin descarga declarada (11 y 14-12) y hora estimada de término de la liberación del 19-12 |
| 24-12-2026 | Dirección General de Aguas, Región Metropolitana | Oficina de Partes Virtual MOP, ingreso N.° 603600 | Uso de la red hidrométrica, observaciones sobre las estaciones 05721016-8, 05748001-7 y 05737029-7, y solicitud de datos validados |

**La versión 2 cambia dos puntos del aporte enviado a la SMA:**

- Los balances de la empresa sí registran descargas el 11-12 en la tarde y el 14-12. Sigue sin registro el pulso de la madrugada del 11-12, y se agrega otro entre el 26 y el 27-11.
- Los datos son compatibles con la hora de término que informó la empresa (23:50 del 20-12). Se retira la estimación de unas 3 horas más tarde.

La masa de Mn se acota, de 240–420 t a 244–298 t de Mn disuelto.

Si alguna institución responde o entrega datos nuevos, se incorporarán en una versión fechada y se indicará aquí.

## Cómo contribuir

Lo más valioso ahora: muestras de Mn (con fecha, hora y punto) aguas abajo de Santiago, datos DGA validados, el informe de fiscalización DFZ-2026-3207 y revisión del modelo. Ver [CONTRIBUTING.md](CONTRIBUTING.md).

## Autor

**Guillermo A. Olivares** — Arquitecto (PUCV), Magíster en Simulación Computacional (Instituto de Matemáticas, PUCV). Contacto: guillermo.olivares@pucv.cl

## Licencia y cita

- Código (`scripts/`, `tools/`): [MIT](LICENSE).
- Texto, figuras y datos derivados: [CC BY 4.0](LICENSE-DATA.md). Los datos de terceros mantienen sus licencias (ver [LICENSE-DATA.md](LICENSE-DATA.md)).
- Contiene datos Copernicus Sentinel modificados (2026). Cauces © colaboradores de OpenStreetMap (ODbL).
- Para citar: [CITATION.cff](CITATION.cff).

---

## English summary

Open, reproducible estimate of the 2026 mining-solution discharge from the Los Bronces mine (Anglo American Sur) into the San Francisco creek and the Mapocho river (Santiago, Chile), using only public data (Chilean environmental regulator SMA, water authority DGA real-time gauges, Sentinel-2, OpenStreetMap).

Key results (v2.0.1): the operator's own water balances add up to 340,000 m³ of process solution between 27 Nov and 20 Dec 2026, plus a 6,500–8,500 m³ overflow on 25 Nov. About 271 t of dissolved manganese above the pre-spill level (10–90% range 244–298 t) passed the Los Almendros gauge, estimated from regulator and water-authority laboratory samples and hourly conductivity. Two releases (26–27 Nov and the early hours of 11 Dec) are absent from those balances. A 1D advection–dispersion model with bed exchange (800 Monte Carlo runs) puts the Mapocho back within 0.1 mg/L of its pre-spill level around mid-January 2027, and the Maipo around 23–24 Dec; the Maipo date holds only for dissolved manganese and rests on an assumed pre-spill level. Version 2 corrects several version 1 results; see `CHANGELOG.md` (Spanish).

The full method is in `docs/metodo.md` (Spanish). Issues and pull requests in English are welcome.
