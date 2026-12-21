"""Carga results/registro_corridas.csv en la tabla public.registro_corridas de Neon (reemplaza su contenido).

Uso (desde reportes/), con las variables de .env (las mismas EVIDENCE_SOURCE__neon__*):
    pip install -r etl/requirements.txt
    python etl/cargar_registro_neon.py [--rama nombre]    # --rama solo documenta en qué rama de Neon se carga

Con DATABASE_URL en el entorno usa esa cadena en vez del .env (así se sube a `production` sin tocar el .env de cada quien):
    DATABASE_URL="$(neon connection-string production --project-id mute-tooth-92205761)" python etl/cargar_registro_neon.py --rama production
(o `bash reportes/etl/subir_a_production.sh`).

Es idempotente: vuelve a crear la tabla con lo que haya en el CSV. Cada integrante debe cargar en SU rama de Neon.
"""
import argparse
import os
from pathlib import Path

import pandas as pd
import psycopg
from dotenv import load_dotenv

AQUI = Path(__file__).resolve().parents[1]
CSV = AQUI.parent / "results" / "registro_corridas.csv"
load_dotenv(AQUI / ".env")


def _env(nombre: str, defecto: str | None = None) -> str:
    valor = os.getenv(f"EVIDENCE_SOURCE__neon__{nombre}", defecto)
    if valor is None:
        raise SystemExit(f"Falta EVIDENCE_SOURCE__neon__{nombre} en .env")
    return valor


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--rama", default="main")
    a = ap.parse_args()
    df = pd.read_csv(CSV)
    url = os.getenv("DATABASE_URL", "").strip()
    if url.startswith("postgres"):  # cadena de conexión solo por entorno (p. ej. neon connection-string production); nunca se imprime
        conexion = psycopg.connect(url)
    else:
        ssl = "require" if _env("ssl", "true").lower() in ("true", "require") else "prefer"
        conexion = psycopg.connect(host=_env("host"), port=int(_env("port", "5432")), dbname=_env("database"),
                                   user=_env("user"), password=_env("password"), sslmode=ssl)
    with conexion as con, con.cursor() as cur:
        columnas = ", ".join(f'"{c}" text' for c in df.columns)
        cur.execute("drop table if exists public.registro_corridas")
        cur.execute(f"create table public.registro_corridas ({columnas})")
        marcadores = ", ".join(["%s"] * len(df.columns))
        cur.executemany(f"insert into public.registro_corridas values ({marcadores})",
                        [tuple(None if pd.isna(v) else str(v) for v in fila) for fila in df.itertuples(index=False)])
    print(f"{len(df)} filas cargadas en public.registro_corridas (rama de Neon: {a.rama}).")


if __name__ == "__main__":
    main()
