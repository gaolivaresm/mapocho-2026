# Memoria de cálculo y método — Derrame Los Bronces–Mapocho 2026

Versión 1 · datos públicos al 24-12-2026 · estimación independiente y preliminar, no oficial.

## Objetivo y resultados

Entre el 25-11 y el 21-12-2026 llegaron al Mapocho unos 0,36 millones de m³ de solución minera de Los Bronces y 240–420 t de manganeso (Mn). Esta memoria documenta cómo se calculó cada cifra del informe (`report/index.html`) y del resumen ejecutivo (`report/resumen_ejecutivo_mapocho_2026.pdf`), para que cualquiera pueda revisarlas o repetirlas.

Alcance: volumen y masa declarados por la autoridad, balance de Mn con la estación DGA de Los Almendros, datación de pulsos, indicios satelitales y un pronóstico de transporte aguas abajo hasta el mar.

| Resultado | Valor | Método |
| --- | --- | --- |
| Volumen de solución descargado | 0,30–0,45 millones de m³ | Integración de caudales declarados (SMA) |
| Mn total al Mapocho | 240–420 t | Conductividad DGA × calibración, más tramo previo al sensor |
| Pulsos no declarados | 3 (11-12 a.m., 11-12 p.m., 14-12) | Umbral de conductividad horaria |
| Cese real de la descarga del 19-12 | ~02:00–03:00 del 21-12 | Fin del pulso en Los Almendros − tiempo de viaje |
| Mapocho bajo 0,2 mg/L de Mn | mediados de enero 2027 | Modelo 1D, Monte Carlo |
| Maipo bajo 0,2 mg/L de Mn | 25–26-12-2026 | Modelo 1D validado con caudal en Cabimbao |

## Fuentes de datos

Todas las cifras vienen de fuentes públicas; las de la DGA son valores en tiempo real, provisorios y sin validar.

| Fuente | Qué aporta | Periodo | Archivo en el repo |
| --- | --- | --- | --- |
| [SMA, expediente D-310-2026](https://snifa.sma.gob.cl/Sancionatorio/Ficha/4797) | Caudales y volúmenes declarados, composición del efluente (03-12: Mn 1.371, Cu 602, Cd 1,27 mg/L) | 25-11 a 17-12 | `data/sma/descargas_declaradas.csv` |
| [SMA, MP-018](https://snifa.sma.gob.cl/General/Descargar/2061200101770) | Descarga del 19–20-12 (340 L/s), cese informado 20-12 23:51 | 19-12 | `data/sma/descargas_declaradas.csv` |
| DGA, Mapocho en Los Almendros (05722002-3) | Caudal, conductividad, pH y turbiedad cada 30 min | 02-12 14:00 a 23-12 | `data/dga/dga_horario_2026.csv` |
| DGA, San Francisco (05721016-8) y Arrayán (05722001-5) | Caudal | 02-12 a 23-12 | `data/dga/dga_horario_2026.csv` |
| DGA, valores sinópticos diarios | Caudal, conductividad y pH diarios | 20-11 a 23-12 | `data/dga/dga_sinoptico_2026.csv` |
| DGA, Rinconada de Maipú (05737029-7) y Maipo en Cabimbao (05748001-7) | Caudal y temperatura, para validar | 15-12 a 24-12 | `data/dga/dga_aguas_abajo_horario.csv` |
| CR2 (CAMELS-CL) | Caudales diarios históricos | 1991–2020 | `data/cr2/` |
| Muestras publicadas (SMA, EXURA para el GORE, prensa) | Mn en el río y en el efluente | 01-12 a 19-12 | `data/muestras/mn_muestras.csv` |
| Sentinel-2 L2A (ESA Copernicus, vía Element84 Earth Search) | Nieve, lagunas de faena, color del cauce | 29-10 a 15-12 | se descarga con `scripts/proc_s2.py` |
| OpenStreetMap (Overpass) | Trazado del cauce Mapocho–Maipo (181 km) | actual | `data/osm/` |

## Volumen y masa declarados

Integrando los caudales que declaró la empresa y fiscalizó la SMA, el volumen total es 0,30–0,45 millones de m³; el valor central usado es 355 mil m³ (27-11 a 20-12) más el rebalse del 25-11.

```math
V = \sum_i Q_i \, \Delta t_i
```

| Episodio | Caudal declarado | Duración | Volumen |
| --- | --- | --- | --- |
| 25-11, rebalse de PLS (pH 2–3) | sin caudalímetro | 03:40–06:30 | 6.500–8.500 m³ (cifra de la empresa) |
| 27-11 a 02-12, descarga neutralizada | ~150 L/s | 4,8 d | ~62 mil m³ |
| 02-12 a 08-12 | 500–648 L/s (03–06-12: 596, 648, 648, 584) | 4,3 d más cola | ~190–330 mil m³ |
| 08-12 23:00 a 09-12 11:00 | ~50 L/s | 12 h | ~2 mil m³ |
| 19-12 a 20-12 23:51, liberación desde muro Cut Off | 340 L/s, baja a 56 L/s | ~44 h | 25–40 mil m³ |

El rango del segundo episodio es amplio porque el caudalímetro estuvo fuera de servicio del 28-11 al 04-12; el 648 L/s del 05-12 es una cifra corregida desde 409.

**Masa por composición del efluente.** Volumen × concentración del efluente (C_eff = 995–1.371 mg/L de Mn, entrada y salida de la planta el 03-12):

```math
M_{Mn} = V \cdot C_{eff} = 355\,000\ \text{m}^3 \times (995\text{--}1\,371)\ \text{g/m}^3 \approx 350\text{--}490\ \text{t}
```

Es una cota alta: supone que la muestra del 03-12 representa todo el periodo, lo que no está demostrado. Con el mismo supuesto, Cu ≈ 150–270 t y Cd ≈ 0,3–0,6 t.

**Control por dilución (05-12).** 0,648 m³/s × 1.371 g/m³ ≈ 0,89 kg/s de Mn. Con 36,4 mg/L en Los Almendros, eso implica un caudal del río de ~25 m³/s si el Mn es conservativo; la DGA midió ~17 m³/s ese día, del mismo orden.

## Balance de manganeso con conductividad en Los Almendros

La conductividad eléctrica (CE) de la DGA sirve como trazador continuo del Mn: entre el 2 y el 21-12 pasaron 165–320 t de Mn por Los Almendros; sumando el tramo previo al sensor, el total queda en 240–420 t.

**Por qué funciona.** La solución de lixiviación trae mucho sulfato y metales disueltos: cada llegada sube la CE del río muy por sobre su base natural (~245–265 µS/cm). El exceso de CE es proporcional a la fracción de solución en el río y, por lo tanto, al Mn.

**Calibración.** Con las cuatro muestras de Mn en Los Almendros del 3 al 6-12 (15,1; 27,6; 36,4 y 29,9 mg/L) y la CE de la misma hora:

```math
C_{Mn}(t) = k \cdot \left[ CE(t) - CE_{base} \right]^{+}, \qquad k = 0{,}022\text{--}0{,}042\ \tfrac{\text{mg/L}}{\mu\text{S/cm}}
```

El rango de k cubre la dispersión entre las cuatro muestras y la incertidumbre de la base. Es la mayor fuente de incertidumbre de las toneladas.

**Masa.** El flujo de Mn se integra hora a hora con el caudal medido Q(t):

```math
M_{Mn} = \sum_{t} Q(t) \cdot k \cdot \left[ CE_{max}(t) - CE_{base} \right]^{+} \cdot 3600\ \text{s}
```

Se usa el máximo horario de CE porque la DGA entrega valores instantáneos cada 30 min; esto puede inflar algo la masa.

| Tramo | Método | Mn (t) |
| --- | --- | --- |
| 2-12 14:00 a 21-12 | Conductividad horaria × caudal | 165–320 |
| 25-11 a 2-12 14:00 (sin sensor) | Rebalse + 150 L/s declarados × C_eff | 75–100 |
| **Total** | | **240–420** |

Con valores diarios en vez de horarios, el desglose es 140–270 t del 2 al 9-12, 8–15 t del 10 al 18-12 y 41–79 t del 19 al 21-12 (188–365 t), coherente con la integración horaria.

**Descarga deducida del río.** El caudal de efluente que explica el Mn medido (`scripts/balance.py`):

```math
Q_{eff} = Q_{río} \cdot \frac{C_{río} - 0{,}2}{C_{eff}}
```

Del 3 al 6-12 da 245–528 L/s (valor central), por debajo de los 584–648 L/s declarados: no hay señal de subdeclaración esos días.

**Removilización desde el lecho.** El 10 y el 13-12 el río traía 3–4 mg/L de Mn con CE y pH de base. Sin aumento de CE no hay solución nueva: ese Mn viene del lecho acidificado. El 12–13-12 la turbiedad llegó a 2.967 NTU sin cambio químico, señal de sedimento resuspendido.

## Detección y datación de pulsos

La serie horaria de Los Almendros muestra seis pulsos de conductividad; tres no tienen descarga declarada (11-12 en la mañana, 11-12 en la tarde y 14-12).

**Criterio.** Un pulso es todo periodo de 2 horas o más con CE_max(t) > CE_base + 60 µS/cm. El umbral queda sobre la variación diaria natural de la base. La masa de cada pulso se integra con la fórmula anterior. Resultado en `data/dga/dga_pulsos_horarios.csv`.

| Pulso en Los Almendros | Pico (µS/cm) | pH mín. | Mn (t) | Declarado |
| --- | --- | --- | --- | --- |
| 19-12 07:00 → 21-12 09:00 | 1.894 (19-12 16:00) | 4,23 | 40–77 | Sí (340 L/s) |
| 14-12 07:00 → 17:00 | 847 (08:00) | 7,24 | 1,7–3,3 | No |
| 11-12 16:00 → 21:00 | 720 (20:00) | 4,67 | 1,2–2,4 | No |
| 11-12 01:00 → 11:00 | 637 (07:00) | 6,13 | 2,0–3,9 | No |
| 09-12 06:00 → 17:00 | 507 (12:00) | 7,26 | 1,9–3,7 | Sí (~50 L/s) |
| 02-12 14:00 → 07-12 21:00 | 1.401 (06-12 10:00) | 4,43 | 119–230 | Sí (27-11 a 08-12) |

**Tiempo de viaje faena → Los Almendros.** La descarga declarada del 08-12 23:00 al 09-12 11:00 aparece en Los Almendros del 09-12 06:00 a 17:00: desfase de 6–7 horas.

**Cese real de la liberación del 19-12.** El pulso dejó de verse en Los Almendros cerca de las 09:00 del 21-12. Restando 6–7 horas, la descarga terminó en la faena hacia las 02:00–03:00 del 21-12, unas 3 horas después del cese informado (20-12 23:51). Supone igual velocidad el 9 y el 21-12; el caudal algo menor del 21-12 alargaría el viaje y acercaría ambas horas.

## Procesamiento satelital Sentinel-2

Las imágenes dan contexto, no concentraciones: muestran el deshielo que sobrecargó la faena, el crecimiento de dos lagunas y un cambio de color del cauce consistente con metales precipitados.

**Datos.** Sentinel-2 L2A desde el catálogo STAC de Element84, cargado con odc-stac a 10 m en UTM 19S (tile 19HCD), del 29-10 al 15-12-2026. Bandas: azul, verde, rojo, NIR, SWIR1 y clasificación de escena (SCL). Píxeles válidos: SCL 2, 4, 5, 6, 7 y 11.

Las pasadas de 14:42 UTC solo cubren el borde oriental del tile. Escenas útiles: 29-10, 08-11, 13-11, 28-11 y 03-12 (32 % de nubes). Del 17 al 23-12 estuvo nublado: no hay imagen del episodio del 19-12.

**Nieve.** En la cuenca alta (~500 km²):

```math
NDSI = \frac{G - S}{G + S}, \qquad \text{nieve} \iff NDSI > 0{,}4 \ \land\ N > 0{,}11
```

Cobertura: 74 % el 29-10, 61 % el 13-11 y 48–50 % el 28-11 y 03-12. El 78 % del 13-12 tiene solo 57 % de píxeles válidos y probablemente confunde nubes con nieve.

**Lagunas de la faena.** Agua = NDWI > 0,05, SWIR1 < 0,08 y no nieve, con NDWI = (G − N)/(G + N). Laguna A (−33,219 / −70,343): 6,7 ha el 29-10 → 12,5 ha el 28-11 → ~15 ha el 03-12 (con nubes). Laguna B: 4,2 → 10,2 ha. La detección es sensible a charcos de deshielo y sombras; la identidad de la laguna A no está confirmada.

**Color del cauce.** El cauce de OSM se cortó en segmentos de 1 km con buffer de 12 m; en cada uno se tomó la mediana de reflectancia verde frente a la línea base de octubre–noviembre:

| Cauce | Cambio verde 28-11 | Cambio verde 03-12 |
| --- | --- | --- |
| San Francisco y Mapocho en Los Almendros | +17 % | +28 % |
| Río Molina (control sin descargas) | +6 % | +15 % |

El exceso de 10–13 puntos sobre el control es consistente con flóculos de hidróxidos metálicos. Solo es un indicio: no hay relación calibrada entre reflectancia y Mn.

## Modelo de transporte aguas abajo

Un modelo 1D de volúmenes finitos con intercambio con el lecho (`scripts/modelo.py`), corrido 800 veces con parámetros inciertos, pronostica que el Mapocho sigue sobre 0,2 mg/L de Mn hasta mediados de enero y el Maipo baja de ese límite el 25–26-12.

**Dominio.** 181 km desde Los Almendros (km 0) por el Mapocho hasta la confluencia con el Maipo (km 92,6, cerca de El Monte) y por el Maipo hasta la desembocadura (km 180,6). Trazado de OSM encadenado por `scripts/cadena.py`. Δx = 500 m (362 celdas), Δt = 120 s, simulación del 25-11-2026 al 22-01-2027.

**Ecuaciones.** Mn disuelto C y Mn en el lecho intercambiable M de cada celda:

```math
\frac{\partial (A C)}{\partial t} + \frac{\partial (Q C)}{\partial x} = \frac{\partial}{\partial x}\left( A D \frac{\partial C}{\partial x} \right) + q_{in} C_{in} - q_{out} C - k_s A C + \frac{M}{\tau_r}
```

```math
\frac{dM}{dt} = (1 - f_{perm})\, k_s A C - \frac{M}{\tau_r}
```

k_s es la tasa de depósito (d⁻¹), τ_r el tiempo de removilización (d) y f_perm la fracción de lo depositado que queda fijada. Advección upwind explícita; dispersión centrada.

**Hidráulica.** El caudal de cada celda es el de Los Almendros más los aportes laterales acumulados menos las extracciones:

```math
v = v_{ref} \left( \frac{Q}{Q_{ref}} \right)^{0{,}4}, \qquad A = \frac{Q}{v}
```

**Condición de entrada en Los Almendros.**

1. 25-11 18:00–24:00: rebalse, C = V_reb · C_PLS / (6 h · Q).
2. 27-11 a 02-12 14:00: descarga declarada, C = Q_eff · C_eff / Q.
3. 02-12 14:00 a 23-12 21:00: C = k · ΔCE horario de la DGA, más r_LA (Mn del lecho aguas arriba) desde el 08-12.
4. Desde el 24-12, sin nuevas descargas: C(t) = C_fondo + C_0 · e^(−t/τ_fc).

**Parámetros muestreados** (uniformes; log-uniformes los marcados con ∗):

| Parámetro | Rango | Base del rango |
| --- | --- | --- |
| k (Mn/ΔCE) | 0,022–0,042 mg/L por µS/cm | Calibración 3–6-12 |
| CE_base | 235–265 µS/cm | Serie DGA |
| V_reb, C_PLS | 6.500–8.500 m³; 500–1.500 mg/L | Empresa; supuesto |
| Q_eff (27-11 a 02-12), C_eff | 0,10–0,20 m³/s; 995–1.371 mg/L | SMA |
| r_LA (Mn del lecho aguas arriba) | 1,5–3,5 mg/L | Muestras 10 y 13-12 |
| C_0 adicional, τ_fc∗ | 1–3 mg/L; 4–20 d | Supuesto |
| Canal San Carlos, Zanjón de la Aguada | 0–4; 1–4 m³/s | Supuesto |
| PTAS La Farfana, Mapocho-Trebal | 5,5–8,8; 3–6,6 m³/s | Supuesto (orden de capacidad) |
| Maipo en la confluencia | 140–190 m³/s | Cabimbao medido (v2) |
| Canales de riego (km 60–85) | 3–10 m³/s hasta el 19-12 12:00 | Supuesto; cierre de bocatomas |
| v_ref cordillera / valle / Maipo | 1,3–2,0 / 0,7–1,3 / 0,6–1,2 m/s | Supuesto |
| D∗ | 10–80 m²/s | Supuesto |
| k_s∗, τ_r∗, f_perm | 0,05–0,6 d⁻¹; 5–40 d; 0,2–0,7 | Supuesto |
| Mn de fondo | 0,05 mg/L (fijo) | Supuesto |

**Filtro de plausibilidad (GLUE).** Se aceptan las simulaciones que reproducen las muestras del 04-12 (EXURA para el GORE): media diaria en Lo Barnechea entre 12 y 26 mg/L (medido 18,8) y razón Quinta Normal / Lo Barnechea entre 0,6 y 0,95 (medido 0,77). Quedan 567 de 800. Se reportan mediana y percentiles 10–90 (`scripts/analiza.py`).

**Resultados por punto** (mediana de la media diaria, mg/L de Mn):

| Punto (km) | Pulso del 19-12: llegada → pico | 24-12 | 31-12 | Bajo 0,2 mg/L desde (p10 a p90) |
| --- | --- | --- | --- | --- |
| Santiago centro (24,6) | 19-12 12:00 → 20:00 (29) | 1,9 | 0,87 | 17-01 (06-01 a después del 21-01) |
| Rinconada de Maipú (54,8) | 19-12 20:00 → 20-12 05:00 (16) | 1,3 | 0,62 | 15-01 (06-01 a después del 21-01) |
| Talagante (81,6) | 20-12 03:00 → 14:00 (13) | 1,2 | 0,57 | 15-01 (05-01 a después del 21-01) |
| El Monte (89,0) | 20-12 05:00 → 18:00 (13) | 1,3 | 0,58 | 16-01 (06-01 a después del 21-01) |
| Confluencia con el Maipo (92,6) | 20-12 06:00 → 17:00 (1,9) | 0,23 | 0,13 | 25-12 (24-12 a 28-12) |
| Maipo en Cabimbao (143,1) | 20-12 16:00 → 21-12 05:00 (1,8) | 0,25 | 0,13 | 26-12 (24-12 a 29-12) |
| Desembocadura (180,6) | 21-12 00:00 → 13:00 (1,7) | 0,25 | 0,14 | 26-12 (24-12 a 30-12) |

Llegada y paso del pulso: cruce del 50 % entre el nivel previo y el pico, sobre la mediana horaria (`scripts/build_pron.py`).

**Destino del Mn** (al 21-01, de 419 t que pasaron por Los Almendros): 341 t al mar (263–414), 48 t a canales de riego antes del cierre (29–74), 20 t en el lecho intercambiable al 23-12 (6–57) y 51 t fijadas.

**Sensibilidad.** Correlación de Spearman entre cada parámetro y la fecha bajo 0,2 mg/L en Talagante (`scripts/sens.py`): τ_fc 0,65; k_s 0,40; τ_r 0,36 (corrida v1; Talagante está aguas arriba de la confluencia, así que el cambio del Maipo no la afecta). Lo que más acotaría el pronóstico es medir Mn en Los Almendros cada 2–3 días.

## Validación con la DGA aguas abajo

El caudal de Rinconada de Maipú confirmó la dilución en el Mapocho; el de Cabimbao mostró que el Maipo trae el doble de lo supuesto, y se recalibró ese aporte.

![Validación de caudales](../results/modelo/validacion_caudales.png)

**Rinconada de Maipú (km 54,8).** El modelo suma Los Almendros, Arrayán, San Carlos, Zanjón de la Aguada y La Farfana: 16–32 m³/s, valor central ~26. Medido: media 26,6 m³/s (15 al 23-12).

**Maipo en Cabimbao (km 143,1).** La versión 1 suponía 25–90 m³/s del Maipo en la confluencia (50–125 m³/s en Cabimbao). Medido: 156–236 m³/s, media 200. En la versión 2 el aporte pasó a 140–190 m³/s y se repitieron las 800 simulaciones.

| Resultado en el Maipo | v1 (supuesto) | v2 (validado) |
| --- | --- | --- |
| Mn en Cabimbao el 24-12 | 0,49 mg/L | 0,25 mg/L |
| Pico del pulso del 19-12 en Cabimbao | 3,8 mg/L | 1,8 mg/L |
| Llegada del pulso al mar | 21-12 07:00 | 21-12 00:00 |
| Maipo bajo 0,2 mg/L | 2–5-01 | 25–26-12 |
| Mn al mar | 307 t | 341 t |

El Mapocho no cambia entre versiones. Con más caudal el Maipo corre más rápido y deposita menos, por eso sube la masa que llega al mar.

Cabimbao no transmitió conductividad, pH ni oxígeno del 15 al 24-12: el paso del pulso no se pudo verificar en la calidad del agua. El 19-12 entre las 22:00 y las 23:00 el caudal en Rinconada cayó ~7 m³/s de golpe sin cambio en Los Almendros; no tiene explicación con los datos disponibles.

## Incertidumbres y supuestos

La mayor incertidumbre de las toneladas es la calibración Mn–conductividad (cuatro muestras); la del pronóstico, qué tan rápido se agota el Mn que todavía entra por Los Almendros.

| Elemento | Estado | Efecto en el resultado |
| --- | --- | --- |
| Caudales y fechas de la SMA | Firme (documento oficial) | — |
| Composición del efluente del 03-12 | Firme, pero una sola muestra | La masa por volumen × C_eff es cota alta |
| Caudalímetro fuera de servicio 28-11 a 04-12 | Dato declarado incompleto | Rango amplio del volumen del 2.º episodio |
| Calibración k de Mn sobre ΔCE | Estimada con 4 muestras | Rango ±30 % de las toneladas |
| Valores DGA en tiempo real | Provisorios, sin validar | Pueden cambiar al validarse |
| CE_max horario como representativa | Supuesto conservador | Puede inflar algo la masa |
| Tiempo de viaje constante (6–7 h) | Supuesto | Hora de cese real ±1–2 h |
| 27,52 mg/L de Mn el 19-12 | No confirmado (declaración del gobernador) | No se usa como dato |
| Ubicación y fecha exactas de las muestras del GORE | No publicadas | Afecta el filtro GLUE |
| Decaimiento τ_fc de la cola en Los Almendros | Supuesto (4–20 d) | Principal factor de la fecha bajo 0,2 mg/L |
| Aportes de plantas de tratamiento y canales | Supuestos | Dilución en el valle y masa a canales |
| Caudal del Maipo | Validado con Cabimbao | — |
| Química (pH, Cu, precipitación) | No modelada | El modelo solo transporta Mn disuelto |
| Imágenes satelitales | Indicios cualitativos | No entran en los cálculos de masa |

**Lo que falta para cerrar el balance:** el informe de fiscalización DFZ-2026-3207 completo, los registros de caudal de la planta cada 5 minutos, los laboratorios de la DGA y la Seremi de Salud, conductividad del San Francisco y mediciones de Mn aguas abajo de Santiago.
