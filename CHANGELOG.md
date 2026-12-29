# Cambios

## 2.1.0 — 29-12-2026

Nuevos datos al 29-12 y cambios en el modelo de transporte. El balance de masa casi no cambia (269 t de Mn disuelto, 243–297; antes 271). El pronóstico sí cambia.

### Resultados que cambian

| Resultado | Versión 2.0.1 | Versión 2.1.0 | Motivo |
| --- | --- | --- | --- |
| Mapocho en Santiago de vuelta a su nivel previo | 13-01 (04-01 a después del 21-01) | 02-01 (27-12 a 07-01); 05-01 con filtración alta | El Mn en San Enrique bajó más rápido que lo supuesto y el caudal subió con el deshielo |
| Mn disuelto después del Zanjón de la Aguada, 21-12 14:19 (medido 1,77 mg/L) | 9,2 mg/L | 5,7 mg/L (4,7–7,3) | Pérdida de Mn disuelto calibrada con muestras DGA |
| Mn al mar al 21-01 | 209 t (162–246) | 77 t (55–125) | La pérdida saca Mn del agua disuelta; puede seguir en partículas |
| Maipo de vuelta a su nivel previo | 23 a 24-12 | 23-12, solo Mn disuelto | Mn disuelto previo del Maipo 0,01–0,05 mg/L, según muestras DGA del 20-12 |

### Datos nuevos

- `data/dga/laboratorio/informes_2026-12-28.json` y `data/dga/laboratorio_mn_2026.csv`: 48 muestras con Mn de 14 informes del Laboratorio Ambiental de la DGA, hasta el 22-12 (informes 428 a 433/26 nuevos).
- `data/muestras/mn_dga_aguas_abajo.csv`: 10 muestras de Mn disuelto bajo Santiago usadas en el peso. Se excluye Hualtatas del 19-12 por inconsistente.
- `data/muestras/mn_oficial.csv`: se agrega Los Almendros, 19-12 14:50 (DGA 429/26), como contraste independiente.
- `data/aguasandinas/san_enrique_reporte_mapocho.csv`: Mn total de Aguas Andinas en la captación San Enrique, leído del gráfico del Reporte Mapocho (gob.cl).
- `data/snowdata/`: derretimiento de nieve SWEET y copia de la serie DGA de 30 minutos de Los Almendros (Snowdata, uso con atribución).
- `data/dga/dga_los_almendros_horario.csv` se extiende del 23-12 21:00 al 28-12 21:00 (`scripts/datos_v21.py`). El caudal de Snowdata es 7–9 m³/s mayor que la serie anterior hasta el 22-12 y coincide desde el 23-12; ver `docs/metodo.md`.

### Modelo

- Entrada del 23-12 20:00 al 29-12 07:00 desde el Mn de San Enrique, porque la conductividad bajó del rango de base y ya no distingue exceso.
- Pérdida de primer orden del Mn disuelto: k_ox1 en el Mapocho bajo Santiago (km 30 a la confluencia), k_ox2 en el Maipo.
- Caudal futuro en Los Almendros por regresión con la media de 7 días del derretimiento (r = 0,86), con el ensamble p25–p75 de Snowdata. Reemplaza el caudal fijo con tendencia.
- Escenario de filtración desde los diques: 0–1,5 L/s, 300–900 mg/L, durante 0–24 días.
- Mn disuelto del Maipo antes de la confluencia como parámetro (0,01–0,05 mg/L; antes 0,05 fijo).
- τ_fc acotado a 2,5–10 días (antes 4–20) y v_ref del valle ampliado a 0,7–1,8 m/s.
- 2.000 simulaciones en paralelo (`python scripts/modelo.py 2000 4`), con peso por las 10 muestras DGA (σ = 0,6 en log; tamaño efectivo 107). Se probó calibrar solo con el Mapocho y validar con el Maipo, pero el modelo quedaba 3 veces bajo en el Maipo el 22-12; ver `docs/metodo.md`.
- La sensibilidad se calcula ahora sobre la fecha de retorno en Santiago centro.

### Informe y resumen

- Pronóstico, contrastes y figura del modelo actualizados; sección nueva sobre la filtración.
- Se corrige una afirmación de la evaluación del 29-12: el caudal en Los Almendros no cayó de 17 a 7,5 m³/s el 23-12; es un cambio entre dos copias provisorias de la DGA.

## 2.0.1 — 26-12-2026

Los cálculos no cambian. Se agrega un contraste y se acota una conclusión.

- Nuevo `data/muestras/maipo_cac_2026-12-20.csv`: Mn total en el río Maipo y en el pozo de Cuncumén, del informe preliminar del Centro de Acción Climática de la PUCV. Solo sirve de contraste.
- Nuevo `results/modelo/contraste_maipo_2026-12-20.csv`. Lo medido (0,51–1,08 mg/L de Mn total) supera al modelo (0,11–0,29 mg/L de Mn disuelto a las 12:00).
- La recuperación del Maipo al 23 o 24-12 se declara válida solo para el Mn disuelto y con un nivel previo supuesto.
- Se corrige en el informe la correlación de τ_fc: 0,55 en lugar de 0,57.

## 2.0.0 — 26-12-2026

Los cálculos se rehicieron con documentos originales de la SMA y la DGA. Las cifras de prensa ya no entran, y ningún resultado de otros modelos se usa como dato.

### Resultados que cambian

| Resultado | Versión 1 | Versión 2 | Motivo |
| --- | --- | --- | --- |
| Volumen descargado | 0,30–0,45 millones de m³ | 340 mil m³ declarados + 6.500–8.500 m³ del 25-11 | Se suman los balances diarios de la empresa |
| Manganeso | 240–420 t | 271 t disuelto (244–298); del orden de 340 t total | Más muestras, todas de laboratorio. La versión 1 usaba las de la junta con el río Molina como si fueran de la estación DGA |
| Descargas sin registro | 3: 11-12 a.m., 11-12 p.m. y 14-12 | 2: 26 a 27-11 y 11-12 a.m. | Los balances sí registran descargas el 11-12 en la tarde y el 14-12 |
| Término de la descarga del 19 al 20-12 | ~3 h después de lo informado | Compatible con lo informado (23:50 del 20-12) | La dispersión del pulso explica el desfase |
| Criterio de recuperación | Bajo 0,2 mg/L de Mn | A menos de 0,1 mg/L sobre el nivel previo | Antes del derrame, el Mapocho ya traía unos 0,20–0,35 mg/L en Los Almendros |
| Recuperación del Maipo | 25 a 26-12 | 23 a 24-12 | Nueva entrada y nuevo criterio |

El Mapocho sigue con recuperación estimada hacia mediados de enero.

### Datos

- Nuevo `data/muestras/mn_oficial.csv`: muestras de laboratorio de la SMA y la DGA.
- Nuevo `data/dga/dga_los_almendros_horario.csv`: media y máximo horarios de conductividad, desde la serie de 30 minutos. El caudal del 2-12 queda vacío, porque la estación no transmitió.
- Nuevo `data/sma/documentos.csv`: enlace y SHA-256 de cada documento usado.
- `data/sma/descargas_declaradas.csv` se reemplaza por los caudales de los balances.
- Se retiran `data/dga/dga_balance_diario.csv` y `dga_balance_periodos.csv`, derivados de la versión 1.

### Modelo

- Dos trazadores: el Mn previo al derrame y el exceso.
- Dos coeficientes Mn–conductividad: agua neutralizada y solución ácida.
- Media horaria de conductividad en lugar del máximo.
- Se elimina el filtro GLUE, que dependía de dos muestras citadas en prensa. Se usan las 800 simulaciones.
- Nuevo contraste con mediciones (`results/modelo/contraste_mediciones.csv`). El modelo falla en el canal Las Mercedes el 7-12.
- Núcleo de cálculo compilado con numba.

## 1.0.0 — 24-12-2026

Primera versión pública.
