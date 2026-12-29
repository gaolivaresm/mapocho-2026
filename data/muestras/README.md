# Muestras

| Archivo | Contenido | Uso |
| --- | --- | --- |
| `mn_oficial.csv` | Laboratorio de la SMA (planillas del titular) y de la DGA | Entrada y calibración del modelo |
| `maipo_cac_2026-12-20.csv` | Río Maipo y pozo de Cuncumén, 20-12-2026. Centro de Acción Climática PUCV, *Informe Resultados Preliminares*, 24-12-2026 | Solo contraste. No entra en los cálculos |
| `mn_muestras.csv` | Cifras citadas en prensa | Contexto |

## Sobre `maipo_cac_2026-12-20.csv`

- **Fuente:** informe preliminar firmado por el Dr. Ariel Muñoz (CAC-PUCV), con análisis del LSA-PUCV y del CEAM-UPLA. Se consultó el [PDF publicado por BioBioChile](https://www.biobiochile.cl/static/documentos/2026/12/rio-maipo.pdf), que también incrusta [Canal 9](https://www.canal9.cl/episodios/2026/12/25/aguas-del-rio-maipo-tendrian-manganeso-sobre-limite-permitido-segun-analisis-preliminar-de-pucv-y-upla). No se encontró en el sitio del Centro.
- **Son concentraciones totales**, con partículas. El modelo calcula Mn disuelto, así que no son directamente comparables.
- **El informe no da la hora de muestreo.** La columna queda vacía.
- **Las coordenadas se leyeron del mapa del informe** (UTM 19S, error de unos cientos de metros). El kilómetro es la posición en el cauce del modelo.
- **Los dos laboratorios difieren.** En P3, el cobre da 0,764 mg/L en uno y 0,098 en el otro.
- El Mn de P4 según la UPLA solo aparece en un gráfico y el último decimal no se lee bien (0,626 o 0,628). Se anota 0,63.
- Aluminio y hierro solo se transcriben donde el informe da la cifra.

## Sobre `mn_dga_aguas_abajo.csv` (versión 2.1)

- **Fuente:** informes 428, 430, 431 y 433/26 del [Laboratorio Ambiental de la DGA](https://sniaqa.mop.gob.cl/informes-laboratorio-ambiental/), extraídos de `data/dga/laboratorio/informes_2026-12-28.json` por `scripts/datos_v21.py` sin cambiar valores.
- **Uso:** las 10 filas entran en el peso de las simulaciones (`scripts/analiza.py`). No son una validación independiente.
- **`km_modelo`** es la posición en el cauce del modelo. La de "después del estero Colina" es aproximada (km 44).
- Se excluye Hualtatas del 19-12: el informe da < 0,007 mg/L de Mn disuelto frente a 22,3 de total, algo físicamente improbable en ese momento del pulso.
