# Derrame minero Los Bronces → Mapocho (2026): balance de masa y pronóstico abierto

Estimación independiente, reproducible y abierta a revisión del vertido de solución minera de la faena Los Bronces (Anglo American Sur) al estero San Francisco y al río Mapocho entre el 25-11 y el 21-12-2026, con datos públicos de la SMA, la DGA, Sentinel-2 y OpenStreetMap.

> **Estado:** versión 1, preliminar, con datos al 24-12-2026. No es una cifra oficial. Los datos de la DGA son provisorios. Buscamos revisión crítica: ver [CONTRIBUTING.md](CONTRIBUTING.md).

*English summary below.*

## Resultados principales

| Resultado | Valor | Cómo |
| --- | --- | --- |
| Volumen de solución descargado | 0,30–0,45 millones de m³ | Caudales declarados ante la SMA |
| Manganeso total al Mapocho | 240–420 t | Conductividad horaria DGA calibrada con muestras de Mn |
| Pulsos sin descarga declarada | 3 (11-12 a.m., 11-12 p.m., 14-12) | Umbral de conductividad en Los Almendros |
| Cese real de la liberación del 19-12 | ~02:00–03:00 del 21-12 (informado: 20-12 23:51) | Fin del pulso − tiempo de viaje de 6–7 h |
| Mapocho bajo 0,2 mg/L de Mn (NCh 1333, riego) | mediados de enero de 2027 | Modelo 1D de transporte, 800 simulaciones |
| Maipo bajo 0,2 mg/L de Mn | 25–26-12-2026 | Modelo validado con caudal medido en Cabimbao |

El método completo, con ecuaciones, parámetros e incertidumbres, está en [docs/metodo.md](docs/metodo.md).

## Contenido

```
data/
  dga/        series DGA en tiempo real (Los Almendros, San Francisco, Arrayán, Rinconada, Cabimbao)
  cr2/        caudales diarios históricos (CR2 / CAMELS-CL)
  sma/        descargas declaradas (SMA D-310-2026, MP-018)
  muestras/   muestras de Mn publicadas, con fuente y grado de confirmación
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
| 1. Balance diario de Mn | `python scripts/balance.py results/balance` | segundos | `results/balance/` |
| 2. Cauce encadenado (OSM) | `python scripts/cadena.py` | segundos | `results/modelo/cadena.json` |
| 3. Modelo Monte Carlo | `python scripts/modelo.py 800 cerradas` | ~6 min con 12 núcleos | `work/mc_cerradas.pkl` (~130 MB) |
| 4. Resúmenes del modelo | `python scripts/analiza.py` | ~1 min | `results/modelo/pronostico.json` |
| 5. Sensibilidad y arribos | `python scripts/sens.py` | ~1 min | `results/modelo/arribo_1912.json` |
| 6. Datos del informe | `python scripts/build_pron.py` | segundos | `report/pron.json` |
| 7. Figura de validación | `python scripts/fig_validacion.py` | segundos | `results/modelo/validacion_caudales.png` |
| 7b. Figura del modelo | `python scripts/fig_modelo.py` | segundos | `results/modelo/fig_modelo.png` |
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

- La calibración Mn–conductividad usa solo 4 muestras (3 al 6-12): las toneladas tienen un margen de ±30 %.
- La fecha de vuelta bajo 0,2 mg/L depende sobre todo de qué tan rápido se agota el Mn que sigue entrando por Los Almendros, que no está medido.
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

Key results: 0.30–0.45 million m³ of process solution and 240–420 t of manganese reached the Mapocho between 25 Nov and 21 Dec 2026, estimated with an hourly conductivity tracer calibrated against Mn samples. Three conductivity pulses (11 and 14 Dec) have no declared discharge. A 1D advection–dispersion model with bed exchange (800 Monte Carlo runs, GLUE-filtered against 4 Dec samples, validated against downstream gauged flows) forecasts the Mapocho staying above the 0.2 mg/L irrigation limit until mid-January 2027, while the Maipo falls below it around 25–26 Dec.

The full method is in `docs/metodo.md` (Spanish). Issues and pull requests in English are welcome.
