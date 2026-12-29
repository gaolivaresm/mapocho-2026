# Snowdata

Datos descargados de <https://snowdata.cl/losbronces/> el 29-12-2026 (archivos generados el 29-12-2026 07:41).

| Archivo | Contenido | SHA-256 (primeros 8) |
| --- | --- | --- |
| `calidad_agua_mapocho_almendros.csv` | Copia de la serie DGA de 30 minutos en Los Almendros (caudal, conductividad, pH, turbiedad) | 34129843 |
| `nieve_swe_derretimiento.csv` | Equivalente en agua de nieve y derretimiento diario por cuenca, modelo SWEET, con ensamble | 8fbe9964 |

**Atribución:** Gonzalo Cortés, Stefan Schauwecker, Álvaro Ayala y Eduardo Yáñez, Snowdata. El sitio permite usar los datos con atribución a los autores y a Snowdata; el uso comercial requiere autorización.

**Uso en este repositorio:**

- La serie DGA extiende `data/dga/dga_los_almendros_horario.csv` después del 23-12 (`scripts/datos_v21.py`). Su caudal difiere de la serie anterior hasta el 22-12; ver `docs/metodo.md`.
- El derretimiento de la cuenca `mapocho_almendros` alimenta la regresión del caudal futuro (`scripts/modelo.py`, función `caudal_futuro`).
