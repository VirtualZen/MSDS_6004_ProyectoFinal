#!/usr/bin/env bash
# Regenera el material del sitio y lo publica en el repositorio de GitHub Pages (el despliegue lo hace su flujo de Actions).
#
# Uso (desde ProyectoFinal/):
#   PAGES_REPO=/ruta/al/clon/MSDS_6004_ProyectoFinal reportes/etl/publicar_pages.sh [--sin-push]
# PAGES_REPO es un clon del repositorio de Pages (el de Paul o tu fork con tus secretos). Conserva su evidence.config.yaml
# (lleva el basePath) y su .github/. No toca Neon: si cambió el registro y quieres la tabla de Neon al día, antes corre
#   python reportes/etl/cargar_registro_neon.py --rama production   (solo tras integrar el PR con las corridas)
set -euo pipefail
cd "$(dirname "$0")/../.."
: "${PAGES_REPO:?define PAGES_REPO con la ruta del clon del repositorio de Pages}"
# el HTML estático necesita el basePath del sitio publicado
SITIO_BASE="$(sed -n 's/^ *basePath: *"\(.*\)".*/\1/p' "$PAGES_REPO/reportes/evidence.config.yaml" | head -1)" uv run python reportes/etl/generar_sitio.py
rsync -a --delete \
  --exclude __pycache__ --exclude node_modules --exclude build --exclude .svelte-kit --exclude .evidence \
  --exclude '.env*' --exclude .neon --exclude evidence.config.yaml --exclude '*.pdf' \
  reportes/ "$PAGES_REPO/reportes/"
uv run python reportes/etl/generar_sitio.py >/dev/null   # vuelve a dejar el material local sin basePath
cd "$PAGES_REPO"
# En el repo de Pages lo generado SÍ se versiona (el flujo de Actions no corre generar_sitio.py): se quita el bloque de .gitignore
sed -i.bak '/^# Generado por etl\/generar_sitio.py/,$d' reportes/.gitignore && rm -f reportes/.gitignore.bak
git add -A
if git diff --cached --quiet; then echo "Sin cambios que publicar."; exit 0; fi
git commit -q -m "Sitio al $(date +%d-%m-%Y\ %H:%M): registro, estado, diagramas, resultados y documentación"
[ "${1:-}" = "--sin-push" ] && { echo "Commit hecho, sin push."; exit 0; }
git push -q origin HEAD && echo "Publicado: el flujo de Actions despliega el sitio."
