"""Escribe reportes/.env (variables EVIDENCE_SOURCE__neon__*) a partir de una cadena de conexión de Neon.

Uso (la cadena NO se pasa como argumento para que no quede en el historial del shell):
    neon connection-string <rama> --project-id <ID> | python3 etl/env_desde_url.py
    # o:  DATABASE_URL='postgresql://...' python3 etl/env_desde_url.py

No imprime la clave. Crea .env con permisos 600 y no sobrescribe uno existente salvo con --forzar.
"""
import os
import stat
import sys
from pathlib import Path
from urllib.parse import unquote, urlparse

RAIZ = Path(__file__).resolve().parent.parent


def main() -> int:
    url = (os.environ.get("DATABASE_URL") or ("" if sys.stdin.isatty() else sys.stdin.read())).strip()
    if not url.startswith("postgres"):
        print("Falta la cadena de conexión (por stdin o DATABASE_URL).", file=sys.stderr)
        return 1
    destino = RAIZ / ".env"
    if destino.exists() and "--forzar" not in sys.argv:
        print(f"{destino} ya existe; usa --forzar para sobrescribirlo.", file=sys.stderr)
        return 1
    u = urlparse(url)
    valores = {
        "host": u.hostname or "",
        "database": (u.path or "/neondb").lstrip("/") or "neondb",
        "user": unquote(u.username or ""),
        "password": unquote(u.password or ""),
        "port": str(u.port or 5432),
        "ssl": "true",
    }
    destino.write_text("".join(f"EVIDENCE_SOURCE__neon__{k}={v}\n" for k, v in valores.items()))
    destino.chmod(stat.S_IRUSR | stat.S_IWUSR)
    print(f"Escrito {destino.name} con host {valores['host']} y base {valores['database']} (clave no mostrada).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
