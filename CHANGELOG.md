# Cambios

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
