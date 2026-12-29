# Memoria de cálculo y método — Derrame Los Bronces–Mapocho 2026

Versión 2.1.0 · 29-12-2026 · datos públicos al 29-12-2026 · estimación independiente y preliminar, no oficial.

## Objetivo y resultados

Entre el 25-11 y el 21-12-2026 llegaron al Mapocho unos 0,35 millones de m³ de solución minera de Los Bronces y 240–300 t de manganeso (Mn) disuelto, por sobre el nivel previo al derrame. Esta memoria documenta cómo se calculó cada cifra del informe (`report/index.html`) y del resumen ejecutivo (`report/resumen_ejecutivo_mapocho_2026.pdf`), para que un tercero pueda revisarlas o repetirlas.

Todos los cálculos usan documentos originales: balances y muestras que la empresa entregó a la SMA, y laboratorio y estaciones de la DGA. La prensa solo da contexto y ningún resultado de otros modelos entra en los cálculos. Los cambios respecto de la versión 1 están en [CHANGELOG.md](../CHANGELOG.md).

| Resultado | Valor | Método |
| --- | --- | --- |
| Volumen declarado, 27-11 a 20-12 | 340 mil m³ | Balances del titular ante la SMA |
| Rebalse del 25-11 | 6.500–8.500 m³ | Cifra de la empresa, sin caudalímetro |
| Mn disuelto que pasó por Los Almendros, 25-11 a 21-12 | 269 t (243–297) | Muestras SMA y DGA + conductividad DGA |
| Mn total, con partículas | del orden de 340 t | Razón total/disuelto de las muestras |
| Descargas sin registro en los balances | 2 (26 a 27-11 y madrugada del 11-12) | Muestras SMA y conductividad DGA |
| Mapocho en Santiago de vuelta a su nivel previo (+0,1 mg/L) | 2-01-2027 (27-12 a 7-01); con filtración alta, 5-01 (hasta el 10-01) | Modelo 1D, 2.000 simulaciones con peso por 10 muestras DGA |
| Maipo de vuelta a su nivel previo (+0,1 mg/L) | 23-12-2026, solo Mn disuelto | Modelo 1D, muestras DGA del 20 y 22-12 |

## Fuentes de datos

Todas las cifras vienen de fuentes públicas; las de la DGA son valores en tiempo real, provisorios y sin validar.

**Fuentes que sostienen la versión 2:**

- [SMA, medida provisional MP-016-2026](https://snifa.sma.gob.cl/MedidaProvisional/Ficha/536): balances diarios de agua y planillas de laboratorio ETFA del titular, reportes del 03 al 23-12, más la planilla complementaria con muestras desde enero de 2026. Los documentos usados, con su enlace y su SHA-256, están en `data/sma/documentos.csv`; las muestras transcritas, en `data/muestras/mn_oficial.csv`, y los caudales, en `data/sma/descargas_declaradas.csv`.
- [DGA, Laboratorio Ambiental](https://sniaqa.mop.gob.cl/informes-laboratorio-ambiental/): informes 391, 397, 405, 407, 408, 411-A, 412-A, 418, 423 y 424 de 2026. Las muestras usadas están en `data/muestras/mn_oficial.csv`.
- DGA, estación Los Almendros cada 30 minutos. La serie se tomó de la recopilación pública de Minería Transparente (CC BY 4.0, datos de la DGA) y coincide con la descarga propia en las 484 horas comparables. Archivo: `data/dga/dga_los_almendros_horario.csv`.

La tabla siguiente conserva las fuentes de la versión 1. Las muestras citadas en prensa (`data/muestras/mn_muestras.csv`) ya no entran en los cálculos.

| Fuente | Qué aporta | Periodo | Acceso |
| --- | --- | --- | --- |
| [SMA, expediente D-310-2026](https://snifa.sma.gob.cl/Sancionatorio/Ficha/4797) | Caudales y volúmenes declarados, composición del efluente (03-12: Mn 1.371, Cu 602, Cd 1,27 mg/L) | 25-11 a 17-12 | PDF público |
| [SMA, MP-016 y MP-018](https://snifa.sma.gob.cl/General/Descargar/2061200101770) | Descarga del 19–20-12 (340 L/s), cese informado 20-12 23:51 | 02-12 y 19-12 | PDF público |
| DGA, Mapocho en Los Almendros (05722002-3) | Caudal, conductividad, pH y turbiedad cada 30 min | 02-12 14:00 a 23-12 | Portal dgasat, captcha manual |
| DGA, San Francisco (05721016-8) y Arrayán (05722001-5) | Caudal | 02-12 a 23-12 | dgasat |
| DGA, Rinconada de Maipú (05737029-7) y Maipo en Cabimbao (05748001-7) | Caudal y temperatura para validar | 15-12 a 24-12 | dgasat |
| CR2 / Boletín DGA | Caudales diarios históricos 1991–2020 y media de nov-2026 (21,2 m³/s) | histórico | descarga directa |
| Muestras en prensa (EXURA para el GORE; SMA; gobernador) | Mn en Los Almendros 03–14-12, Lo Barnechea y Quinta Normal 04-12 | 01-12 a 19-12 | prensa |
| Sentinel-2 L2A (ESA Copernicus, vía Element84 Earth Search) | Nieve, lagunas de faena, color del cauce | 29-10 a 15-12 | STAC público |
| OpenStreetMap | Trazado del cauce Mapocho–Maipo (181 km) | actual | Overpass |

Las series de la DGA se bajaron a mano desde un navegador, porque el portal exige un captcha. Ver [descarga_dga.md](descarga_dga.md).

## Volumen y masa declarados

Los balances que la empresa entregó a la SMA suman 340.254 m³ entre las 14:00 del 27-11 y el fin de la descarga del 20-12. Con los caudales redondeados de `data/sma/descargas_declaradas.csv`, la suma da 339.907 m³. A eso se agrega el rebalse del 25-11, de 6.500 a 8.500 m³.

El volumen de cada episodio es la integral del caudal declarado en el tiempo:

```math
V = \sum_i Q_i \, \Delta t_i
```

| Episodio | Caudal declarado | Volumen |
| --- | --- | --- |
| 25-11, rebalse de solución ácida (pH 2–3) | sin caudalímetro | 6.500–8.500 m³ |
| 27-11 14:00 a 07-12 14:00 | medias diarias de 24, 87, 86, 190, 329, 384, 596, 648, 584 y 39 L/s | 256.297 m³ |
| 08-12 23:00 a 09-12 11:00 | ~50 L/s | ~2.200 m³ |
| 11 al 18-12, rebalses y filtraciones | 10–50 L/s, por horas | ~3.700 m³ |
| 19-12 00:00 a 20-12 23:50 | 608, 594, 451 y 175 L/s | 77.969 m³, de ellos 71.309 de solución ácida |

Estos caudales son declarados, no medidos. La empresa los calcula por diferencia en el balance de la planta, y en varios rebalses anota que no hubo medición directa. La planilla del 23-12 separa la solución ácida en una columna y el agua neutralizada en otra hoja; sumadas, dan lo mismo que la planilla del 22-12. Para el 19-12, la SMA consignó 340 L/s en la resolución MP-018 y el balance posterior de la empresa informó 608.

**Masa por composición del efluente, 27-11 a 07-12.** El volumen declarado se multiplica por el Mn disuelto del efluente neutralizado, medido entre el 3 y el 6-12 (1.371, 902, 822 y 1.116 mg/L):

```math
M_{Mn} = V \cdot C_{eff} = 256\,297\ \text{m}^3 \times (822\text{--}1\,371)\ \text{g/m}^3 \approx 211\text{--}351\ \text{t}
```

En el mismo periodo pasaron por Los Almendros unas 182 t (160–203). La diferencia puede ser Mn que precipitó en el camino, un efluente menos concentrado que las muestras o un caudal declarado mayor que el real. Con estos datos no se pueden separar las tres causas.

**Control del 04-12.** La DGA midió 15,4 mg/L de Mn disuelto en Los Almendros a las 12:58, con un caudal medio de 18,1 m³/s ese día. Eso equivale a unos 280 g/s. Los 596 L/s declarados, con un efluente de 902 mg/L, darían unos 540 g/s.

## Balance de manganeso con conductividad en Los Almendros

Entre el 25-11 y el 21-12 pasaron por Los Almendros unas 271 t de Mn disuelto (244–298), por sobre el nivel previo al derrame. La conductividad eléctrica (CE) de la DGA sirve como trazador continuo desde el 2-12; antes se usan las muestras de la SMA.

**Por qué funciona.** La solución de lixiviación trae mucho sulfato y metales disueltos, así que cada llegada sube la CE del río muy por sobre su base natural (~245–265 µS/cm). El exceso de CE sobre la base es proporcional a la fracción de solución en el río y, por lo tanto, al Mn.

**Punto de muestreo.** El punto que la empresa llama “Mapocho en Los Almendros” (RM-LA) está en la junta con el río Molina, unos 5 km en línea recta aguas arriba de la estación DGA. Ahí el agua trae más Mn que en la estación: 27,6 frente a 15,4 mg/L el 4-12, 3,17 frente a 1,34 el 10-12 y 2,05 frente a 0,90 el 17-12. La versión 1 usaba esas muestras como si fueran de la estación.

**Calibración.** La relación entre Mn y CE se ajusta con ambos valores medidos en la misma muestra: 36 en la junta, 7 aguas arriba de San Enrique y 3 de la DGA en Los Almendros. Se usa un coeficiente para el agua neutralizada y otro para la solución ácida del 19 al 21-12:

```math
C_{Mn}(t) = k \cdot \left[ CE(t) - CE_{base} \right]^{+} + r(t), \qquad k_1 = 0{,}015\text{--}0{,}024, \quad k_2 = 0{,}019\text{--}0{,}032\ \tfrac{\text{mg/L}}{\mu\text{S/cm}}
```

r(t) es el Mn que sigue pasando sin pulso de conductividad desde el 8-12. Sale de las muestras en agua mezclada: 1,34 mg/L el 10-12, 0,98 el 17-12 y 0,89 el 18-12. Del 21 al 23-12 es 0,60, lo que queda de esas muestras al descontar el efecto de la CE.

**Masa.** El flujo de Mn se integra hora a hora con el caudal medido Q(t):

```math
M_{Mn} = \sum_{t} Q(t) \cdot \left( C_{Mn}(t) - C_{previo} \right) \cdot 3600\ \text{s}
```

Se usa la media horaria de CE, no el máximo. El 2-12 la estación no transmitió caudal: ese día se interpola entre los 22,3 m³/s del 1-12 a las 23:00 y los 21,4 del 3-12 a las 00:00. La serie de 30 minutos trae ese día como cero, y aquí se deja vacío. Antes del 2-12 a las 14:00 no hay CE en la estación. Para ese tramo se toman las muestras de la junta y se multiplican por 0,50–0,70, que es la razón entre el exceso de CE en la estación y en la junta durante los pulsos.

| Tramo | Mn disuelto (t) | Rango 10–90 % |
| --- | --- | --- |
| 25-11 a 26-11 12:00, rebalse | 9 | 7–11 |
| 26-11 12:00 a 27-11 22:00 | 10 | 9–11 |
| 27-11 22:00 a 02-12 14:00 | 69 | 59–77 |
| 02-12 14:00 a 07-12 | 114 | 91–133 |
| 08-12 a 18-12 | 21 | 18–24 |
| 19-12 a 21-12 | 50 | 40–59 |
| **Total** | **271** | **244–298** |

**Mn total.** En la junta, el Mn total fue 1,15 a 1,2 veces el disuelto (mediana). El 20-12, aguas arriba de San Enrique, fue 2,5 veces: 44,4 mg/L totales y 17,5 disueltos. Con esas razones, el total sería del orden de 340 t, pero el 20-12 depende de una sola muestra en agua mezclada.

**Descarga deducida del río.** Para comparar con lo declarado, el caudal de efluente que explica el Mn medido es:

```math
Q_{eff} = \frac{M_{Mn,\,d\acute{\imath}a}}{86\,400\ \text{s} \cdot C_{eff}}
```

Del 3 al 6-12 da 243–319 L/s con un efluente de 1.000 mg/L, bajo los 357–621 L/s declarados como media de cada día. No hay señal de subdeclaración en esos días.

**Mn sin pulso de conductividad.** Entre el 10 y el 18-12, el agua mezclada traía 0,9–1,3 mg/L con CE y pH de base, varias veces el nivel previo. Puede venir del lecho acidificado o de filtraciones pequeñas; los datos no permiten separarlos. El 12 y 13-12 la turbiedad llegó a 2.967 NTU sin cambio químico, señal de sedimento removido.

## Detección y datación de pulsos

Los balances de la empresa no registran dos descargas que sí muestran las mediciones: una entre el 26 y el 27-11, y otra en la madrugada del 11-12.

**26 a 27-11.** En SF-VTO, bajo la faena, la CE subió de 1.490 µS/cm el 26-11 a las 11:11 a 2.050 a las 16:59 y a 2.910 el 27-11 a las 13:41. En la junta con el Molina, el Mn pasó de 4,5 mg/L el 26-11 a 11,6 el 27-11 a las 08:29. Los balances registran 0 L/s hasta las 14:00 del 27-11. El Mn que pasó por Los Almendros en ese tramo, unas 10 t, equivale a 6–14 mil m³ de efluente. Una parte podría ser cola del rebalse del 25-11.

**Criterio.** Un pulso es todo periodo de 2 horas o más con CE_max(t) > CE_base + 60 µS/cm. El umbral de 60 µS/cm queda sobre la variación diaria natural de la base. La masa de cada pulso es la parte k · ΔCE de la fórmula anterior. Resultado en `results/balance/pulsos.csv`.

| Pulso en Los Almendros | Pico (µS/cm) | pH mín. | Mn disuelto (t) | ¿Hay descarga en los balances? |
| --- | --- | --- | --- | --- |
| 19-12 07:00 → 21-12 09:00 | 1.894 (19-12 16:00) | 4,23 | 38–57 | Sí, 78 mil m³ |
| 14-12 07:00 → 17:00 | 847 (08:00) | 7,24 | 1,3–1,9 | Sí: 130 m³/h de 00:15 a 01:00 y 50 L/s de 09:00 a 18:00 |
| 11-12 16:00 → 21:00 | 720 (20:00) | 4,67 | 1,1–1,5 | Sí: rebalse de 100 m³/h de 11:00 a 15:30, menor que lo deducido |
| 11-12 01:00 → 11:00 | 637 (07:00) | 6,13 | 1,4–2,0 | No |
| 09-12 06:00 → 17:00 | 507 (12:00) | 7,26 | 1,4–2,0 | Sí, 50 L/s |
| 02-12 14:00 → 07-12 21:00 | 1.401 (06-12 10:00) | 4,43 | 91–133 | Sí |

**Tiempo de viaje faena → Los Almendros.** Va de 6 a 8 horas. La descarga del 08-12 a las 23:00 llegó a las 06:00 del 9-12. La del 19-12 a las 00:00 llegó entre las 07:00 y las 08:00.

**Término de la descarga del 19 al 20-12.** Los datos son compatibles con la hora que informó la empresa, las 23:50 del 20-12. La CE terminó de caer en Los Almendros entre las 08:00 y las 10:00 del 21-12, unas 8 a 10 horas después. La dispersión del pulso y un río algo más lento explican ese desfase. Se retira la conclusión de la versión 1, que situaba el término unas 3 horas más tarde.

## Procesamiento satelital Sentinel-2

Las imágenes dan contexto, no concentraciones: muestran el deshielo que sobrecargó la faena, el crecimiento de dos lagunas y un cambio de color del cauce consistente con metales precipitados.

**Datos.** Sentinel-2 L2A (reflectancia de superficie) desde el catálogo STAC de Element84, cargado con odc-stac a 10 m en UTM 19S, tile 19HCD, del 29-10 al 15-12-2026. Bandas: azul, verde, rojo, NIR, SWIR1 y la clasificación de escena (SCL). Píxeles válidos: SCL 2, 4, 5, 6, 7 y 11 (sin nubes ni sombras).

Las pasadas de 14:42 UTC solo cubren el borde oriental del tile y dejan fuera la faena. Escenas útiles: 29-10, 08-11, 13-11, 28-11 y 03-12 (32 % de nubes). Del 17 al 23-12 estuvo nublado, así que no hay imagen del episodio del 19-12.

**Nieve.** Índice normalizado de nieve con verde (G), SWIR1 (S) y NIR (N), en la cuenca alta (~500 km²):

```math
NDSI = \frac{G - S}{G + S}, \qquad \text{nieve} \iff NDSI > 0{,}4 \ \land\ N > 0{,}11
```

Cobertura: 74 % el 29-10, 61 % el 13-11 y 48–50 % el 28-11 y 03-12. El 78 % del 13-12 tiene solo 57 % de píxeles válidos y probablemente confunde nubes con nieve.

**Lagunas de la faena.** Agua = NDWI > 0,05, SWIR1 < 0,08 y no nieve, con NDWI = (G − N)/(G + N). Laguna A (−33,219 / −70,343): 6,7 ha el 29-10 → 12,5 ha el 28-11 → ~15 ha el 03-12 (con nubes). Laguna B: 4,2 → 10,2 ha. La detección es sensible a charcos de deshielo y sombras; la identidad de la laguna A no está confirmada.

**Color del cauce.** El cauce de OSM se cortó en segmentos de 1 km con un buffer de 12 m. En cada segmento se tomó la mediana de reflectancia verde y se comparó contra la línea base de octubre–noviembre:

| Cauce | Cambio verde 28-11 | Cambio verde 03-12 |
| --- | --- | --- |
| San Francisco y Mapocho en Los Almendros | +17 % | +28 % |
| Río Molina (control sin descargas) | +6 % | +15 % |

El exceso de 10–13 puntos sobre el control es consistente con turbidez por flóculos de hidróxidos metálicos. Solo es un indicio: no hay relación calibrada entre reflectancia y Mn.

## Modelo de transporte aguas abajo

Un modelo 1D de volúmenes finitos con intercambio con el lecho (`scripts/modelo.py`), corrido 2.000 veces con parámetros inciertos y con un peso por su ajuste a 10 muestras DGA, pronostica que el Mapocho en Santiago vuelve a su nivel previo hacia el 2-01 (27-12 a 7-01) y que el Maipo ya estaba en el suyo el 23-12, en Mn disuelto. La filtración desde los diques puede atrasar el retorno en Santiago unos 3 días en la mediana y hasta el 10-01. El modelo sigue por separado el Mn previo al derrame y el exceso.

**Dominio.** 181 km de cauce desde Los Almendros (km 0) por el Mapocho hasta la confluencia con el Maipo (km 92,6, cerca de El Monte) y por el Maipo hasta la desembocadura en Llolleo–Santo Domingo (km 180,6). Trazado de OpenStreetMap encadenado por `scripts/cadena.py`. Celdas de Δx = 500 m (362 celdas), paso de tiempo Δt = 120 s, simulación horaria del 25-11-2026 al 22-01-2027.

**Ecuaciones.** Para el Mn disuelto C (masa en agua m) y el Mn en el lecho intercambiable M de cada celda:

```math
\frac{\partial (A C)}{\partial t} + \frac{\partial (Q C)}{\partial x} = \frac{\partial}{\partial x}\left( A D \frac{\partial C}{\partial x} \right) + q_{in} C_{in} - q_{out} C - k_s A C + \frac{M}{\tau_r}
```

```math
\frac{dM}{dt} = (1 - f_{perm})\, k_s A C - \frac{M}{\tau_r}
```

k_s es la tasa de depósito (d⁻¹), τ_r el tiempo de removilización (d) y f_perm la fracción de lo depositado que queda fijada (óxidos, enterramiento). La advección es upwind explícita; la dispersión, centrada.

**Hidráulica.** El caudal en cada celda es el de Los Almendros más los aportes laterales acumulados menos las extracciones. La velocidad sigue una relación de potencia y el área sale de continuidad:

```math
v = v_{ref} \left( \frac{Q}{Q_{ref}} \right)^{0{,}4}, \qquad A = \frac{Q}{v}
```

**Condición de entrada en Los Almendros.**

1. 25-11 12:00 a 02-12 14:00: muestras de la SMA en la junta con el Molina, multiplicadas por f y desfasadas 1,5 horas.
2. 02-12 14:00 a 23-12 20:00: C = k · ΔCE con la media horaria de la DGA, más r(t) desde el 08-12.
3. 23-12 20:00 a 29-12 07:00 (versión 2.1): la conductividad en Los Almendros bajó de 288 a 222 µS/cm, bajo el rango de CE_base, y ya no distingue exceso. La entrada sale del Mn medido en San Enrique por Aguas Andinas (Mn total, publicado en Reporte Mapocho), multiplicado por la razón disuelto/total r_d, con el mismo convenio que las muestras SMA de San Enrique en r(t). Se ancla en la muestra SMA del 23-12 11:16.
4. Desde el 29-12 07:00: el exceso decae exponencialmente, C(t) = (C_0 − F_0) · e^(−t/τ_fc) + F(t). F es la filtración desde los diques (abajo).

**Pérdida de Mn disuelto (versión 2.1).** Las muestras DGA del 18 y 21-12 bajo Santiago tienen entre la mitad y un quinto del Mn disuelto que daba la versión 2.0, y en ellas el 45–55 % del Mn está en partículas. Se agrega una pérdida permanente de primer orden, k_ox (oxidación a óxidos de Mn y adsorción a partículas), que actúa sobre ambos trazadores desde el km 30: k_ox1 en el Mapocho bajo (km 30 a 92,6) y k_ox2 en el Maipo.

```math
\frac{\partial (A C)}{\partial t} = \ldots - k_{ox}\, A C
```

**Caudal futuro (versión 2.1).** Después del último dato medido (28-12) el caudal de Los Almendros sale del derretimiento de nieve de la cuenca a Los Almendros estimado por Snowdata (modelo SWEET, asimilado hasta el 26-12 y proyección después): Q = a + b · media de 7 días del derretimiento, ajustada con los caudales diarios del 24-11 al 28-12 (r = 0,86). El residuo del 28-12 se disipa con 5 días de constante. Cada simulación toma un cuantil del ensamble (z_q, normal estándar, sobre p25–p75) y un error multiplicativo q_err. Snowdata advierte que su proyección más allá de 15 días es un escenario. Las curvas están en `results/modelo/caudal_pronostico.csv`.

**Filtración desde los diques (versión 2.1).** El reporte del titular a la SMA del 25-12, citado por BioBioChile el 28-12, informa ~1 L/s de solución no neutralizada que llega al estero San Francisco desde los diques del 19-12, y ~184 m³ del 23 al 25-12. Sernageomin reconoce "filtraciones provenientes de los diques" en Reporte Mapocho (29-12). No hay análisis publicado de esa filtración. Se modela como escenario: q_fil (0–1,5 L/s) con la concentración c_fil (300–900 mg/L; 881 mg/L es el PLS de entrada a planta del 25-12), que dura t_fil días desde el 29-12. Su parte ya presente en la medición del 29-12 no decae; si q_fil · c_fil supera el exceso medido ese día, se escala hasta igualarlo.

**Peso por muestras DGA (versión 2.1).** Cada simulación recibe un peso exp(−½ Σ (ln((m+0,02)/(o+0,02))/σ)²), con σ = 0,4, por su ajuste a las 6 muestras DGA de Mn disuelto del 18 y 21-12 en el Mapocho bajo (informes 428 y 431/26). Los resultados salen de un remuestreo sistemático según esos pesos. Las 4 muestras DGA del Maipo del 20 y 22-12 (informes 430 y 433/26) no entran en el peso y sirven de validación. La versión 2.0 había retirado un filtro que dependía de muestras citadas en prensa; este usa solo informes del laboratorio de la DGA.

**Parámetros muestreados** (uniformes; log-uniformes los marcados con ∗):

| Parámetro | Rango | Base del rango |
| --- | --- | --- |
| k₁ (hasta el 18-12) | 0,015–0,024 mg/L por µS/cm | Muestras SMA y DGA con Mn y CE |
| k₂ (19 al 23-12) | 0,019–0,032 mg/L por µS/cm | Muestras SMA del 19 y 20-12 |
| CE_base | 245–265 µS/cm | Serie DGA |
| f (estación / junta) | 0,50–0,70 | Exceso de CE en ambos puntos |
| Escala de r(t) | 0,8–1,25 | Supuesto |
| Mn previo en Los Almendros | 0,20–0,35 mg/L | Mediana 2026 en la junta (0,6 disuelto) por la razón de las muestras sin pulso |
| τ_fc∗ | 2,5–10 d (2.0: 4–20 d) | Decaimiento medido en San Enrique, 23 a 28-12: ~3,6 d |
| r_d (disuelto/total en San Enrique) | 0,80–0,95 | Muestras SMA en San Enrique, 17 a 23-12 |
| Canal San Carlos, Zanjón de la Aguada | 0–4; 1–4 m³/s | Supuesto |
| PTAS La Farfana, Mapocho-Trebal | 5,5–8,8; 3–6,6 m³/s | Capacidad de diseño |
| Maipo en la confluencia | 140–190 m³/s | Cabimbao medido |
| Canales de riego (km 60–85) | 3–10 m³/s hasta el 19-12 12:00 | Supuesto; cierre de bocatomas |
| v_ref cordillera / valle / Maipo | 1,3–2,0 / 0,7–1,8 / 0,6–1,2 m/s | Supuesto (valle ampliado en 2.1) |
| k_ox1∗ (Mapocho bajo), k_ox2∗ (Maipo) | 0,05–10; 0,01–2 d⁻¹ | Muestras DGA 18 y 21-12 (peso) |
| Mn disuelto del Maipo antes de la confluencia | 0,01–0,05 mg/L (2.0: 0,05 fijo) | DGA 20-12: 0,03–0,04 mg/L en Cabimbao y la desembocadura |
| z_q, q_err (caudal futuro) | normal estándar; 0,85–1,15 | Ensamble de Snowdata |
| q_fil, c_fil, t_fil (filtración) | 0–1,5 L/s; 300–900 mg/L; 0–24 d | Reporte del titular del 25-12 |
| D∗ | 10–80 m²/s | Literatura ríos de grava |
| k_s∗, τ_r∗, f_perm | 0,05–0,6 d⁻¹; 5–40 d; 0,2–0,7 | Supuesto |
| Mn de los demás aportes | 0,03–0,08 mg/L (fijo) | Supuesto |

**Peso por muestras DGA (versión 2.1).** Cada simulación recibe un peso w ∝ exp(−½ Σ (ln((m+0,02)/(o+0,02))/σ)²) por su ajuste a 10 muestras de Mn disuelto del Laboratorio Ambiental de la DGA (`data/muestras/mn_dga_aguas_abajo.csv`): Mapocho después del estero Colina, después del Zanjón de la Aguada y en El Monte el 18 y el 21-12, Cabimbao el 20 y el 22-12, desembocadura el 20-12 y puente Lo Gallardo el 22-12. σ = 0,6 en logaritmo natural (un factor ~1,8) representa el error de una muestra puntual bajo confluencias, la hora y el laboratorio. Los percentiles se calculan sobre un remuestreo sistemático con esos pesos (`scripts/analiza.py`). Tamaño efectivo: 107 de 2.000 simulaciones (413 distintas).

Se probó primero calibrar solo con las 6 muestras del Mapocho y dejar las 4 del Maipo como validación. Con σ = 0,4, el tamaño efectivo era 73, y el modelo quedaba 3 veces bajo lo medido en Cabimbao y Lo Gallardo el 22-12 (0,15 frente a 0,45 y 0,48): la pérdida que ajusta el Mapocho borra el pulso antes de llegar al Maipo. Por eso entran las 10 muestras y **no hay validación independiente aguas abajo de Santiago**. Aun con las 10, ninguna simulación ajusta las dos zonas: el modelo queda 1,5–3 veces alto antes de El Monte y 1,5 veces bajo en el Maipo el 22-12. Explicaciones posibles: mezcla incompleta bajo las confluencias (las muestras del 21-12 después del Colina y del Zanjón se tomaron en la cola del pulso, con horas de diferencia), aportes laterales que el modelo no tiene (estero Lampa, Zanjón) o una pérdida que no es de primer orden.

**Por qué no se usa el límite de 0,2 mg/L como fin del episodio.** En 2026, antes del derrame, la mediana de Mn disuelto en la junta ya era 0,6 mg/L, lo que equivale a unos 0,2–0,35 en Los Almendros. Por eso se informa cuándo cada punto vuelve a menos de 0,1 mg/L sobre su nivel previo.

**Resultados por punto** (mediana de la media diaria, mg/L de Mn disuelto):

| Punto (km) | Pulso del 19-12: llegada → pico (mg/L) | 24-12 | 31-12 | Nivel previo | Vuelve a su nivel previo (+0,1) desde (p10 a p90) |
| --- | --- | --- | --- | --- | --- |
| Santiago centro (24,6) | 19-12 12:00 → 15:00 (21) | 0,63 | 0,32 | 0,19 | 02-01 (27-12 a 07-01) |
| Rinconada de Maipú (54,8) | 19-12 19:00 → 20-12 03:00 (8,2) | 0,34 | 0,17 | 0,10 | 27-12 (25-12 a 03-01) |
| Talagante (81,6) | 20-12 02:00 → 08:00 (4,7) | 0,23 | 0,11 | 0,06 | 25-12 (25-12 a 01-01) |
| El Monte (89,0) | 20-12 03:00 → 16:00 (4,2) | 0,21 | 0,10 | 0,05 | 25-12 (25-12 a 01-01) |
| Confluencia con el Maipo (92,6) | 20-12 04:00 → 13:00 (0,64) | 0,06 | 0,04 | 0,03 | 22-12 (22-12 a 23-12) |
| Maipo en Cabimbao (143,1) | 20-12 16:00 → 21-12 02:00 (0,54) | 0,06 | 0,04 | 0,03 | 23-12 (23-12 a 23-12) |
| Desembocadura (180,6) | 21-12 00:00 → 13:00 (0,49) | 0,06 | 0,04 | 0,03 | 23-12 (23-12 a 23-12) |

Llegada y paso del pulso se definen como el cruce del 50 % entre el nivel previo y el pico, sobre la mediana horaria.

**Destino del Mn** (al 21-01, de 269 t que habrían pasado por Los Almendros): 77 t al mar (55–125), 17 t a canales de riego antes del cierre (10–28) y 166 t que salen del agua disuelta (115–209), ya sea fijadas en el lecho o como pérdida de primer orden (k_ox). Al 23-12 había otras 5 t en el lecho intercambiable (2–15). En la versión 2.0, sin k_ox, llegaban al mar 209 t. Las muestras DGA de Mn total muestran que entre la mitad y casi todo el Mn aguas abajo viaja en partículas (Cabimbao 20-12: 0,48 total y 0,04 disuelto), así que lo que "sale" del disuelto puede seguir viajando en suspensión. El modelo no lo sigue.

**Filtración desde los diques.** El titular informó a la SMA el 25-12 una filtración de ~1 L/s de PLS, con 881 mg/L de Mn a la entrada de planta (citado por BioBioChile el 28-12). Se modela como una carga constante q_fil · c_fil (0–1,5 L/s; 300–900 mg/L) durante t_fil días (0–24) después del 29-12. Fecha de retorno en Santiago (mediana y p10–p90) según la carga:

| Carga de Mn de la filtración | Simulaciones | Santiago centro | Talagante |
| --- | --- | --- | --- |
| < 0,15 g/s (sin o baja) | 249 | 02-01 (27-12 a 04-01) | 25-12 |
| 0,15–0,6 g/s | 1.102 | 02-01 (30-12 a 06-01) | 25-12 |
| ≥ 0,6 g/s (≥ 1 L/s a ~600 mg/L) | 649 | 05-01 (31-12 a 09-01) | 25-12 |

Con 11 m³/s en Los Almendros, 1 L/s a 881 mg/L suma ~0,08 mg/L, comparable al margen de +0,1 mg/L que define el retorno. La conductividad ya no puede detectarlo: la subiría unos pocos µS/cm.

**Sensibilidad.** Correlación de rango de Spearman entre cada parámetro y la fecha de retorno en Santiago centro (`scripts/sens.py`, sin pesos): k_s 0,46; τ_fc 0,39; r_scale 0,37; Mn previo −0,25; τ_r 0,22; f_perm −0,19; q_fil 0,17. Lo que más acotaría el pronóstico es un análisis de la filtración y medir Mn disuelto en Los Almendros cada 2–3 días.

## Validación con la DGA aguas abajo

El modelo reproduce la dilución medida en Rinconada de Maipú y las concentraciones medidas hasta Hualtatas y Los Almendros. Aguas abajo de Santiago depende de la pérdida calibrada (ver "Peso por muestras DGA"), y falla en el canal Las Mercedes.

![Validación de caudales](../results/modelo/validacion_caudales.png)

**Rinconada de Maipú (km 54,8).** El modelo suma en ese punto Los Almendros, Arrayán, San Carlos, Zanjón de la Aguada y La Farfana: 16–32 m³/s, con valor central ~26. Medido: media 26,6 m³/s. No hubo que ajustar nada.

**Maipo en Cabimbao (km 143,1).** Medido: 156–236 m³/s, media 200. El aporte del Maipo en la confluencia, 140–190 m³/s, se fijó con ese dato, así que no es una prueba independiente.

**Caudal en Los Almendros después del 23-12.** La serie del modelo se extendió al 28-12 con la copia de 30 minutos de la DGA que publica Snowdata (`scripts/datos_v21.py`). En las 482 horas en que se superponen, la conductividad coincide exactamente, pero el caudal de Snowdata es 7–9 m³/s mayor hasta el 22-12 y coincide desde el 23-12. Los dos son datos provisorios de la DGA, bajados en fechas distintas, y la DGA puede haber corregido la curva de descarga entre medio. El modelo usa la serie del repositorio hasta el 23-12 y la de Snowdata después. La "caída" de 17 a 7,5 m³/s el 23-12 que se ve en la copia de Snowdata es un artefacto de ese cambio. El caudal sube a 11,5 m³/s el 28-12 con el deshielo.

**Concentraciones de Mn disuelto (mg/L).** Las muestras de "calibración" entran en la entrada o en el peso; las "independientes" no. Tabla completa en `results/modelo/contraste_mediciones.csv`:

| Punto y hora | Medido | Modelo (p10–p90) | Fuente | Uso |
| --- | --- | --- | --- | --- |
| Los Almendros, 04-12 12:58 | 15,4 | 18,1 (14,9–21,1) | DGA 405/26 | entrada |
| Aguas arriba de San Enrique, 19-12 11:39 | 48,2 | 35 (30–43) | SMA | entrada |
| Mapocho en Hualtatas, 17-12 09:50 | 0,68 | 0,72 (0,62–0,86) | DGA 424/26 | independiente |
| Los Almendros, 19-12 14:50 | 32,4 | 31 (27–38) | DGA 429/26 | independiente |
| Canal Las Mercedes, 07-12 11:54 | 5,74 | 1,3 (1,0–2,4) en Rinconada | DGA 407/26 | independiente |
| Desp. estero Colina, 18-12 / 21-12 | 0,28 / 3,59 | 0,49 / 7,5 | DGA 428 y 431/26 | peso |
| Desp. Zanjón de la Aguada, 18-12 / 21-12 | 0,20 / 1,77 | 0,42 / 5,7 | DGA 428 y 431/26 | peso |
| El Monte, 18-12 / 21-12 | 0,19 / 3,51 | 0,19 / 2,7 | DGA 428 y 431/26 | peso |
| Cabimbao, 20-12 / 22-12 | 0,04 / 0,45 | 0,05 / 0,29 | DGA 430 y 433/26 | peso |
| Desembocadura 20-12 / Lo Gallardo 22-12 | 0,03 / 0,48 | 0,04 / 0,32 | DGA 430 y 433/26 | peso |
| San Enrique, Aguas Andinas, 24 a 29-12 | 0,83 → 0,39 → 0,58 | 0,73 → 0,35 → 0,50 | Reporte Mapocho | entrada (Mn total × r_d) |

En Las Mercedes el contraste empeoró respecto de la versión 2.0 (2,3), porque la pérdida nueva baja el Mn en Rinconada. El sitio exacto de esa muestra no se comparó con la bocatoma. La muestra DGA de Hualtatas del 19-12 (disuelto < 0,007 frente a 22,3 total) se excluye por inconsistente.

**Mn total en el Maipo, 20-12.** El Centro de Acción Climática de la PUCV tomó tres muestras del río entre Cuncumén y la desembocadura ([informe preliminar del 24-12](https://www.biobiochile.cl/static/documentos/2026/12/rio-maipo.pdf)). Solo sirven de contraste y no entran en los cálculos (`results/modelo/contraste_maipo_2026-12-20.csv`):

| Punto (km aproximado) | Mn total medido, PUCV / UPLA | Mn disuelto del modelo a las 12:00 (p10–p90) |
| --- | --- | --- |
| P1 (134,5) | 0,51 / 0,97 | 0,19 (0,05–0,59) |
| P4 (172,2) | 0,66 / 0,63 | 0,05 (0,03–0,06) |
| P3 (176,8) | 0,74 / 1,08 | 0,05 (0,03–0,06) |

Las muestras de la DGA del mismo día lo explican en buena parte: 0,48 mg/L de Mn total y 0,04 de disuelto en Cabimbao, y 0,44 total y 0,03 disuelto en la desembocadura. El Mn del Maipo venía casi todo en partículas, que el modelo no sigue. El Mn disuelto previo del Maipo (0,01–0,05 mg/L) ahora se apoya en esas muestras.

Cabimbao no transmitió conductividad, pH ni oxígeno del 15 al 24-12, así que el paso del pulso no se pudo verificar en la calidad del agua. El 19-12 entre las 22:00 y las 23:00 el caudal en Rinconada cayó ~7 m³/s de golpe sin cambio en Los Almendros; no tiene explicación con los datos disponibles.

## Incertidumbres y supuestos

La mayor incertidumbre de las toneladas es la relación Mn–conductividad y el Mn en partículas; la del pronóstico, el depósito en el lecho, el ritmo al que se agota el Mn que entra por Los Almendros y la filtración desde los diques.

| Elemento | Estado | Efecto en el resultado |
| --- | --- | --- |
| Muestras de laboratorio SMA y DGA | Firme (planillas e informes originales) | — |
| Caudales de descarga | Declarados por la empresa, calculados por diferencia | Volumen y masa por efluente |
| Calibración k de Mn sobre CE | 46 muestras, solo 10 en agua mezclada | ±10 % del total, ±20 % de cada pulso |
| Mn en partículas | No modelado | El total supera al disuelto; mucho más el 20-12 |
| Tramo 25-11 a 02-12 | Sin CE en la estación; escalado desde la junta | ±13 % de 88 t |
| Valores DGA en tiempo real | Provisorios, sin validar | Pueden cambiar al validarse |
| Mn previo aguas abajo de Los Almendros | Supuesto en el Mapocho; en el Maipo, apoyado en las muestras DGA del 20-12 | Fecha de retorno en el valle |
| Pérdida de Mn disuelto (k_ox) | Calibrada con 10 muestras; no ajusta Mapocho y Maipo a la vez | Concentraciones bajo Santiago y masa al mar (77 t, 55–125) |
| Filtración desde los diques | Caudal y concentración del titular, citados por prensa | Atraso de 0–7 días en el retorno en Santiago |
| Caudal futuro | Regresión con el deshielo (r = 0,86); el ensamble no incluye lluvia | Dilución después del 29-12 |
| Mn total de Aguas Andinas en San Enrique | Leído de un gráfico; medición puntual desde el 23-12 | Entrada del 23 al 29-12 |
| Decaimiento τ_fc de la cola | 2,5–10 d, acotado por San Enrique del 23 al 28-12 | Segundo factor de la fecha de retorno |
| Aportes de plantas de tratamiento y canales | Supuestos | Dilución en el valle y masa a canales |
| Dispersión numérica del esquema (~200 m²/s) | Mayor que la dispersión física supuesta | Suaviza los pulsos cortos |
| Química (pH, Cu, precipitación) | Solo una pérdida de primer orden del Mn disuelto | El modelo no transporta Mn en partículas |
| Imágenes satelitales | Indicios cualitativos | No entran en los cálculos de masa |

**Lo que falta para cerrar el balance:** el informe de fiscalización DFZ-2026-3207 completo, los registros de caudal de la planta cada 5 minutos, los laboratorios de la Seremi de Salud y más mediciones de Mn aguas abajo de Santiago.

## Reproducibilidad

Los pasos y comandos están en el [README](../README.md#cómo-reproducir). El modelo usa una semilla por simulación (0 a 1.999), así que una nueva corrida entrega los mismos resultados.

## Fuentes

- [SMA, expediente D-310-2026](https://snifa.sma.gob.cl/Sancionatorio/Ficha/4797)
- [SMA, formulación de cargos (PDF)](https://snifa.sma.gob.cl/General/Descargar/2060100101657)
- [SMA, MP-018-2026](https://snifa.sma.gob.cl/General/Descargar/2061200101770)
- [DGA, red hidrométrica en tiempo real](https://snia.mop.gob.cl/dgasat/pages/dgasat_main/dgasat_main.htm)
- [Element84 Earth Search (Sentinel-2 L2A)](https://earth-search.aws.element84.com/v1)
- [Informe interactivo](https://gaolivaresm.github.io/mapocho-2026/)
