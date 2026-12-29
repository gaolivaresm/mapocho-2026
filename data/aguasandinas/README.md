# Aguas Andinas: Mn en la captación San Enrique

`san_enrique_reporte_mapocho.csv` transcribe los rótulos del gráfico "Índice de Manganeso en el río Mapocho"
publicado en [Reporte Mapocho](https://www.gob.cl/reportemapocho/) (Gobierno de Chile, fuente Aguas Andinas),
versión del 29-12-2026 07:00 (`gr-29dic.png`, SHA-256 `13e80c719b912e6d6596fd3d7ce753dab84a45401d7687b305954295deff2730`).

- Hasta el 22-12 el gráfico muestra el **peak del día**; desde el 23-12, **mediciones puntuales**. Así lo dice la nota del gráfico.
- El gráfico no indica si es Mn total o disuelto ni la hora, salvo la del 29-12 (07:00). Se tratan como **Mn total**.
- La escala vertical del gráfico no es proporcional: se usan solo los rótulos, nunca la posición de los puntos.
- El 22-12 no tiene rótulo y queda vacío.
- **Uso en el modelo (v2.1):** las mediciones del 23 al 29-12 fijan la entrada en Los Almendros después del 23-12, cuando la conductividad ya no distingue exceso (ver `docs/metodo.md`). Los peaks diarios no se usan.
