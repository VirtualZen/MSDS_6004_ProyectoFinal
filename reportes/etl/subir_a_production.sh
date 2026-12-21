#!/usr/bin/env bash
# Sube results/registro_corridas.csv a la tabla public.registro_corridas de la rama `production` de Neon (reemplaza su contenido).
# Se corre cada vez que terminan corridas (regla de Paul, 20-dic). Requiere `neon login` hecho por quien lo corre; la cadena de
# conexión viaja solo por el entorno de este proceso y no se imprime ni se guarda.
set -euo pipefail
cd "$(dirname "$0")/.."
DATABASE_URL="$(neon connection-string production --project-id mute-tooth-92205761)" \
  env -u VIRTUAL_ENV uv run --with pandas --with "psycopg[binary]" --with python-dotenv python etl/cargar_registro_neon.py --rama production
