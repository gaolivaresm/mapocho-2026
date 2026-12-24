"""Rutas del repositorio. Todos los scripts leen y escriben relativo a la raíz."""
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"          # datos de entrada (DGA, CR2, OSM, muestras)
RES = ROOT / "results"        # resultados derivados, versionados
WORK = ROOT / "work"          # intermedios pesados (cubo Sentinel-2, pickles del Monte Carlo), no versionados
REPORT = ROOT / "report"      # informe interactivo y resumen ejecutivo
for d in (RES / "modelo", RES / "satelite", RES / "balance", WORK):
    d.mkdir(parents=True, exist_ok=True)
