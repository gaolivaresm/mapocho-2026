# Cómo bajar y actualizar los datos de la DGA

Los datos hidrométricos en tiempo real están en la red de la Dirección General de Aguas:
<https://snia.mop.gob.cl/dgasat/pages/dgasat_main/dgasat_main.htm> → "Ver Datos".

El portal no admite descarga automatizada (responde 403 a clientes sin navegador) y exige un reCAPTCHA.
Este proyecto **no** intenta evitarlo: cada descarga la hace una persona en su navegador.

## Pasos

1. Elegir hasta 3 estaciones y pulsar "Ver Parámetros".
2. Marcar como máximo **6 parámetros** en total (con más, el portal no devuelve la tabla y no avisa).
3. "Datos en tablas" → "Valores Instantáneos (horarios)" → "Rango de Fechas".
4. Resolver el captcha y pulsar **Ver Tabla** de inmediato (el captcha vence en ~2 minutos).
5. En la página de resultados, abrir la consola (F12), pegar `tools/extraer_dga.js` y presionar Enter. Se descarga `dga_instantaneos.csv` con todas las páginas.
6. Agregar a `data/dga/` con nombre descriptivo y documentar estación, parámetros y fechas en el PR.

## Estaciones usadas

| Código | Estación | Parámetros con datos (dic-2026) |
| --- | --- | --- |
| 05722002-3 | Río Mapocho en Los Almendros | caudal, conductividad, pH, turbiedad |
| 05721016-8 | Río San Francisco antes junta Estero Yerba Loca | caudal (no transmitió conductividad ni pH) |
| 05722001-5 | Estero Arrayán en La Montosa | caudal |
| 05737029-7 | Río Mapocho en Puente Rinconada de Maipú | nivel, caudal |
| 05748001-7 | Río Maipo en Cabimbao | caudal, temperatura (conductividad, pH y oxígeno sin datos del 15 al 24-12) |
| 05737019-K | Río Mapocho en El Trebal | sin parámetros transmitidos |

## Formato de `data/dga/`

- `dga_horario_2026.csv`: una fila por hora; `Q` caudal de Los Almendros (m³/s, media), `CE_max` máximo horario de conductividad (µS/cm), `pH_min` mínimo horario, `turb` turbiedad (NTU), `Q_SF` y `Q_AR` caudales de San Francisco y Arrayán.
- `dga_aguas_abajo_horario.csv`: medias horarias de caudal en Rinconada y Cabimbao y temperatura del agua en Cabimbao.
- `dga_sinoptico_2026.csv`: valores sinópticos diarios (mín., máx., media).

Son valores provisorios en tiempo real. Cuando la DGA publique los datos validados (Banco Nacional de Aguas), conviene reemplazarlos y volver a correr el balance y el modelo.
