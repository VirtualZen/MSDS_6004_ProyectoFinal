"""Copia results/registro_corridas.csv a sources/registro/ para que Evidence lo lea sin credenciales.

Uso (desde reportes/):  python etl/sincronizar_registro.py
"""
from pathlib import Path
import shutil

AQUI = Path(__file__).resolve().parents[1]
ORIGEN = AQUI.parent / "results" / "registro_corridas.csv"
DESTINO = AQUI / "sources" / "registro" / "registro_corridas.csv"

if not ORIGEN.exists():
    raise SystemExit(f"No existe {ORIGEN}")
shutil.copyfile(ORIGEN, DESTINO)
print("copiado:", DESTINO.relative_to(AQUI))
