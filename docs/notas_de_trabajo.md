# Notas de trabajo (cronológicas). Para el método consolidado ver `metodo.md`.

> Estas notas documentan la **versión 1** (23 y 24-12-2026) y se conservan como registro. Varias cifras cambiaron en la versión 2: ver [CHANGELOG.md](../CHANGELOG.md).

# Mapocho 2026 (Los Bronces → estero San Francisco → Mapocho): datos declarados y primera estimación

Corte: 23-12-2026. Fuente principal: SMA, formulación de cargos D-310-2026 (Res. Ex. N°1, 17-12-2026)
https://snifa.sma.gob.cl/Sancionatorio/Ficha/4797 · PDF https://snifa.sma.gob.cl/General/Descargar/2060100101657
Medidas provisionales: MP-016-2026 (02-12) y MP-018-2026 (19-12) https://snifa.sma.gob.cl/General/Descargar/2061200101770

## Caudales y volúmenes declarados
| Fecha | Dato | Quién lo declara |
|---|---|---|
| 25-11 03:40–06:30 | Rebalse de PLS ácido (pH 2–3): **6.500–8.500 m³** (cifra anterior: 5.600 m³). El canal de rebalse no tenía caudalímetro | Anglo, informe de contingencia (citado por SMA) |
| desde 27-11 22:00 | Descarga de solución neutralizada al San Francisco | Anglo |
| 01-12 | ~150 L/s | SMA, inspección |
| 02-12 tarde | ~500 L/s | Anglo |
| 03–06-12 | 596 / 648 / 584 L/s (≈158.000 m³ en total). El 648 de 05-12 es la cifra corregida desde 409, porque el caudalímetro estuvo fuera de servicio entre 28-11 y 04-12 | Anglo / SMA |
| 08-12 23:00 – 09-12 11:00 | ~50 L/s | Anglo |
| 19-12 | Liberación de PLS en el muro Cut Off: **340 L/s** (1.230 m³/h); baja a ~200 m³/h (56 L/s) | SMA (MP-018) |
| 20-12 23:51 | Se informa el fin de las descargas | Anglo |
| Tope de la RCA 3159/2007 §7.8 f | 880 L/s, y solo el excedente sobre la capacidad de recirculación | RCA |

## Concentraciones (mg/L)
- Efluente neutralizado, 03-12 (laboratorio ETFA): pH 4,995 · Mn disuelto 1.371 · Cu 602 · Cd 1,27
- Entrada a la planta de neutralización, 03-12: Mn 995, pH 3,0 (a la salida el Mn sale más alto que a la entrada: las dos muestras no son comparables)
- Mapocho en la bocatoma de San Enrique, 01-12: Mn 7,012 (SMA). La planta trata como máximo 0,7–1,2
- Mapocho en Los Almendros: Mn 15,1 (03-12), 27,6 (04-12), 36,4 (05-12), 29,9 (06-12), 3,2 (10-12), 4,1→10,9 (13→14-12)
- Estero San Francisco: Mn 0,74 antes del evento → 16,9 (14-12) · 36,2 (14-12, punto más cercano a la faena)
- Estudio del GORE, 04-12: El Arrayán 18,8 · Parque de la Familia 14,4 (límite NCh 1333 para riego: Mn 0,2)
- 19-12: 27,52 en el Mapocho (dicho por el gobernador; no aparece en ningún documento oficial)

## Primera estimación (orden de magnitud)
- Episodio 1 (25-11): 6,5–8,5 mil m³
- Episodio 2 (27-11 a ~08-12): ~250–400 mil m³. Caudal integrado: 150 L/s × 4,8 d + 500–650 L/s × 4,3 d + la cola; el rango sube por la medición defectuosa del caudalímetro
- Episodio 3 (19–20-12): ~25–40 mil m³ (≈44 h, con un peak de 342 L/s y bajada a 56 L/s)
- **Total ≈ 0,3–0,45 millones de m³ de solución de proceso**
- Si la muestra del 03-12 fuera representativa (no está demostrado): Mn ≈ 300–600 t, Cu ≈ 150–270 t, Cd ≈ 0,3–0,6 t. Hay que tomarlo como cota alta.
- Control por dilución, 05-12: 0,648 m³/s × 1.371 g/m³ ≈ 0,89 kg/s de Mn. Con 36 mg/L en Los Almendros, eso implica un Q del Mapocho de ~25 m³/s (si el Mn se comporta como conservativo). Hay que contrastarlo con la estación DGA 05722002-3.

## Satélite disponible (bbox -70.55,-33.42,-70.22,-33.12; tile S2 19HCD)
- Sentinel-2 L2A, escenas despejadas: línea base 08, 10 y 13-11 · evento 25-11, 27-11, 28-11, 30-11 (22 %), 03-12 (32 %), 05-12 (28 %), 15-12. Del 17 al 23-12 todo está nublado
- Landsat 8/9: 26-11, 27-11, 05-12 (13 %), 13-12 (33 %)

## Brechas
No son públicos: el IFA DFZ-2026-3207 completo, los registros de caudal cada 5 min, el volumen total, los resultados de laboratorio de la DGA y la Seremi, ni la serie en tiempo real de Los Almendros (hay que bajarla del portal DGA). Tampoco hay registros RETC/DS90 de Los Bronces (hay que consultar retc.mma.gob.cl directamente).

---
# Resultados del procesamiento (24-12-2026)

## Caudal del Mapocho (DGA)
- Los Almendros (05722002-3), media mensual: oct-2026 16,6 · **nov-2026 21,2 m³/s** (2,4× la media 1991–2020; Boletín DGA de noviembre 2026)
- Estimación para diciembre: 21,2 × (0,61–1,30; mediana 0,84, de los 20 años con noviembre ≥ 14 m³/s) → **~18 m³/s (rango 13–24)**
- El San Francisco más el Yerba Loca aportan históricamente ~32 % de Los Almendros en nov-dic, o sea ~6 m³/s
- La serie horaria (que trae caudal, pH y conductividad) está en snia.mop.gob.cl/dgasat detrás de un reCAPTCHA; hay que bajarla a mano (ver `descarga_dga.md`)

## Balance de Mn (results/balance/)
- Método: Q_eff = Q_rio·(C_rio − 0,2)/C_eff, con C_eff entre 995 y 1.371 mg/L y Q_rio entre 13 y 24 m³/s
- **01 y 03–06-12: la descarga inferida es compatible con la declarada** (230–550 L/s centrales frente a 596–648 declarados; los rangos se traslapan)
- **10, 13 y 14-12: el río sigue llevando Mn equivalente a ~45–160 L/s (rango 28–257) cuando no había descargas declaradas.** Hay dos explicaciones posibles: descargas no informadas (la SMA detectó una el 11-12 y CIPER cuenta ≥9 hasta el 14-12) o removilización de Mn desde el lecho acidificado. Con los datos públicos no se pueden distinguir
- 19-12: 27,52 mg/L implica ~420 L/s (rango 260–660), compatible con los 340 L/s declarados (pero el dato de 27,52 no está confirmado)
- Masa de Mn: volumen declarado (355 mil m³) × C_eff da **350–490 t**. Las muestras en Los Almendros entre el 01 y el 14-12 dan **215–400 t**. Ambas cifras son coherentes, del orden de 300–450 t

## Sentinel-2 (results/satelite/satelite_resumen.png)
- Las pasadas de 14:42 UTC (25, 27 y 30-11, 05 y 15-12) solo cubren el borde oriental del cuadrante, sin la faena ni los cauces. Las escenas útiles completas son 29-10, 08-11, 13-11, 28-11 y 03-12 (con 32 % de nubes); el 13-12 es parcial
- Nieve en la cuenca alta (~500 km²): 74 % el 29-10 → 61 % el 13-11 → **48–50 % el 28-11 / 03-12**. Es un deshielo fuerte, que calza con el aumento de entrada de agua a la faena (2.800 frente a 800 m³/h). El alza al 78 % del 13-12 tiene 57 % de cobertura visible y es probable que sean nubes clasificadas como nieve
- Cauce: la reflectancia verde subió **+17 % (28-11) y +28 % (03-12)** en el San Francisco y en el Mapocho a la altura de Los Almendros. En el Molina, que sirve de control, subió +6 % y +15 %. El exceso de ~10–13 puntos es consistente con turbidez por flóculos de metales precipitados, pero solo sirve como indicio: no permite derivar concentraciones
- Cuerpos de agua en la faena: la detección no es robusta (charcos de deshielo, sombras, nubes). La señal más estable está en -70,3425 / -33,219: pasa de 6–7,5 ha a 15,3 ha el 03-12. Queda sin confirmar
- Del episodio del 19–20-12 no hay imagen útil: el cielo estuvo cubierto del 17 al 23-12

---
# Datos DGA en tiempo real (bajados el 23-12-2026; valores sinópticos diarios, provisorios)
Archivos: data/dga/dga_sinoptico_2026.csv, data/dga/dga_balance_diario.csv, data/dga/dga_balance_periodos.csv
- Q en Los Almendros: 17,6 (20-11) → 21,4 (01-12) → 17,2 (05-12) → 10,3 (14-12) → 8,2 m³/s (22-12)
- Q en San Francisco a.j. Yerba Loca: 1,4 → ~3,6 m³/s (02–06-12) → 2,1–2,3. Esta estación no transmitió conductividad ni pH
- Conductividad en Los Almendros (desde 02-12): base ~260 µS/cm. Medias de 840–1.190 los días 02–06-12; pulsos de máx. 720 (11-12, pH mín. 4,67) y 847 (14-12); 1.206/1.298/551 los días 19/20/21-12, con pH medio 4,43 el 20-12; vuelve a la base el 22-12
- Relación Mn/conductividad sobre la base (muestras 03–06-12): 0,022–0,042 mg/L por µS/cm
- Mn integrado: 2–9 dic 140–270 t · 10–18 dic 8–15 t (11-12 ~6 t; 14-12 ~4 t) · 19–21 dic 41–79 t → **188–365 t** (sin contar 25-11 a 01-12)
- 10 y 13-12: Mn de 3–4 mg/L con conductividad y pH de base → removilización, no solución fresca. 11 y 14-12: pulsos → descargas no declaradas

## Datos horarios DGA Los Almendros (02-12 14:00 a 23-12), bajados el 23-12

Archivos: `data/dga/dga_horario_2026.csv` (máx. CE y mín. pH por hora, turbiedad, caudales LA/SF/Arrayán) y `data/dga/dga_pulsos_horarios.csv`.
Criterio de pulso: CE > base + 60 µS/cm durante ≥ 2 h. Mn = Q · k · ΔCE, k = 0,022–0,042 mg/L por µS/cm.

| Pulso | Pico | pH mín | Mn (t) | Declarado |
|---|---|---|---|---|
| 02-12 14:00 → 07-12 21:00 | 1.401 (06-12 10:00) | 4,43 | 119–230 | sí |
| 09-12 06:00 → 17:00 | 507 (12:00) | 7,26 | 1,9–3,7 | sí (~50 L/s) |
| 11-12 01:00 → 11:00 | 637 (07:00) | 6,13 | 2,0–3,9 | **no** |
| 11-12 16:00 → 21:00 | 720 (20:00) | 4,67 | 1,2–2,4 | **no** |
| 14-12 07:00 → 17:00 | 847 (08:00) | 7,24 | 1,7–3,3 | **no** |
| 19-12 07:00 → 21-12 09:00 | 1.894 (19-12 16:00) | 4,23 | 40–77 | sí (340 L/s) |

- Tiempo de viaje faena → Los Almendros ≈ 6–7 h (pulso del 9-12 vs descarga declarada 8-12 23:00 a 9-12 11:00).
- 19-12: llegada 08:00 (CE 368 → 1.577, pH 7,3 → 4,4 en una hora); fin ~09:00 del 21-12, o sea, cese real en faena hacia las 02–03 h del 21-12, unas 3 h después del cese informado (20-12 23:51).
- 12–13-12: turbiedad de hasta 2.967 NTU sin cambio de CE ni de pH = resuspensión del lecho.
- Total Mn por conductividad, del 2 al 21-12: 165–320 t; con la estimación del 25-11 al 2-12, el total queda en 240–420 t.

## Pronóstico aguas abajo (corrido el 23-12-2026 de noche)

**Modelo** (`scripts/modelo.py`, ~2 s por simulación): transporte 1D de Mn disuelto por 181 km, de Los Almendros a la desembocadura del Maipo. Mapocho, 92,6 km hasta la confluencia con el Maipo en El Monte; luego Maipo, 88 km. Cauce sacado de OSM con `scripts/cadena.py`.
- Celdas de 500 m, Δt = 120 s. Advección upwind, dispersión y lecho de dos compartimentos: depósito k_s, removilización con constante τ_r y una fracción que queda fijada.
- Entrada en Los Almendros:
  - 25-11: rebalse de PLS.
  - 27-11 a 02-12: descarga declarada de ~150 L/s × C_eff.
  - Desde el 02-12 14:00: k·ΔCE horario de la DGA, más 1,5–3,5 mg/L removilizados desde el 08-12.
  - Pronóstico desde el 24-12: lo que entra hoy decae exponencialmente, con τ de 4 a 20 días y sin nuevas descargas.
- Aportes supuestos (m³/s):
  - Estero Arrayán: dato DGA.
  - Canal San Carlos: 0–4.
  - Zanjón de la Aguada: 1–4.
  - PTAS La Farfana: 5,5–8,8.
  - PTAS Mapocho-Trebal: 3–6,6.
  - Maipo en la confluencia: 140–190 (v2, ajustado a Cabimbao medido; la v1 suponía 25–90).
- Canales de riego: retiran 3–10 m³/s entre los km 60 y 85 hasta el cierre de las 19 bocatomas (19-12 12:00).
- Velocidad: v = v_ref·(Q/Q_ref)^0,4. Valores de v_ref: 1,3–2,0 m/s en la cordillera, 0,7–1,3 en el valle y 0,6–1,2 en el Maipo. Dispersión D: 10–80 m²/s.
- Monte Carlo con 800 simulaciones. Filtro GLUE: muestras del 4-12 en Lo Barnechea (18,8 mg/L) y Quinta Normal (14,4 mg/L), de EXURA para el GORE. Quedaron 567.

**Resultados (mediana [p10–p90]):**
- Pulso del 19–21-12: llegó a Talagante el 20-12 a las 03:00, a El Monte a las 05:00, a la confluencia con el Maipo a las 06:00, a Cabimbao a las 16:00 y al mar hacia las 00:00 del 21-12. En el Maipo se diluyó ~7 veces (pico en Cabimbao ~1,8 mg/L). Calza con la denuncia de peces muertos en La Patera (El Monte), publicada el 23-12.
- Hoy, 24-12: unos 1,9 mg/L en Santiago, 1,2 en Talagante y 0,23–0,25 en el Maipo.
- 31-12: unos 0,9 mg/L en Santiago, 0,6 en Talagante y 0,13 en el Maipo.
- Vuelta a menos de 0,2 mg/L:
  - Mapocho: hacia el 14–20 de enero, con p10 el 5–8-01. Entre 25 % y 45 % de las simulaciones siguen sobre 0,2 el 21-01.
  - Maipo: hacia el 25–26-12 (rango del 24-12 al 30-12).
- Destino del manganeso:
  - 341 t [263–414] al mar (con más caudal en el Maipo se deposita menos).
  - 48 t [29–74] a los canales de riego antes del cierre.
  - 20 t [6–57] en el lecho al 23-12, que pueden volver al agua.
  - 51 t fijadas.
- Sensibilidad de la fecha en Talagante (correlación de Spearman): τ de la cola en Los Almendros 0,65, k_s 0,40, τ_r 0,36. El dato que más acotaría el pronóstico es Mn medido en Los Almendros cada 2–3 días.
- Tiempos de viaje desde Los Almendros con el caudal actual: Santiago 5 h, Talagante 22 h, Cabimbao 35 h, mar 43 h. Desde la faena hay que sumar 6–7 h.

**Limitaciones:**
- Validación con caudales DGA del 15 al 24-12 (`data/dga/dga_aguas_abajo_horario.csv`): Rinconada de Maipú 19–36 m³/s (media 26,6) frente a ~26 modelado; Cabimbao 156–236 (media 200), lo que obligó a subir el aporte del Maipo. Cabimbao no transmitió conductividad, pH ni oxígeno; no hay estación activa en El Monte ni datos en El Trebal.
- En Rinconada el caudal cayó ~7 m³/s de golpe el 19-12 entre las 22:00 y las 23:00, sin cambio equivalente en Los Almendros. Sin explicación con los datos disponibles (¿desvío o planta detenida?).
- Siguen supuestos: aportes de plantas y extracción de canales.
- La fecha de muestreo del 4-12 viene del estudio del GORE, y el sitio exacto no está publicado.
- El modelo no simula pH ni cobre.
- Mn de fondo: 0,05 mg/L.
