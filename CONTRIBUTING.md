# Cómo contribuir

Este proyecto existe para que la estimación se pueda revisar, corregir y mejorar en público. Toda crítica fundada es bienvenida, especialmente la que cambia un resultado.

## Qué es más útil ahora

1. **Datos de Mn medidos** aguas abajo de Santiago (Talagante, El Monte, Maipo), con fecha, hora, punto (coordenadas) y laboratorio. Son los que permiten validar el pronóstico.
2. **Muestras en Los Almendros** posteriores al 19-12: acotan la cola del decaimiento, el parámetro que más pesa en la fecha de recuperación.
3. **Documentos oficiales** no incorporados: informe de fiscalización DFZ-2026-3207, registros de caudal de la planta, resultados de laboratorio de la Seremi de Salud.
4. **Datos DGA validados** cuando se publiquen, para reemplazar los provisorios.
5. **Revisión del método**: calibración Mn–conductividad, estructura del modelo, supuestos de caudales laterales y canales.

## Cómo proponer un cambio

- **Error o duda:** abre un *issue* indicando la cifra, el archivo o la sección de `docs/metodo.md`, y la evidencia.
- **Datos nuevos:** PR con el archivo en `data/` y, en la descripción, la fuente con enlace, fecha de acceso, unidades y qué tan confirmado está (oficial, laboratorio, prensa). Si son muestras, agrégalas manteniendo las columnas: a `data/muestras/mn_oficial.csv` si vienen de un informe de laboratorio o documento oficial, y a `data/muestras/mn_muestras.csv` si vienen de prensa. Solo las primeras entran en los cálculos.
- **Cambios al cálculo:** PR que modifique `scripts/` y regenere las salidas afectadas en `results/` y `report/`. Explica qué cambia en los resultados principales (tabla del README) actualiza `docs/metodo.md` y anota el cambio en `CHANGELOG.md`.

## Reglas

- Solo datos públicos o que tengas derecho a publicar. Nada de datos personales.
- Cada número con su fuente. Si un dato no está confirmado, márcalo así.
- No subas archivos pesados intermedios (`work/`): el cubo Sentinel-2 y los pickles del Monte Carlo se regeneran con los scripts.
- Para el portal DGA no automatices el captcha: sigue `docs/descarga_dga.md`.
- Discusión respetuosa y centrada en la evidencia. Las críticas al método son el objetivo del proyecto.

Issues y PR en español o en inglés.
