# reportes/: paneles del Proyecto Final con Evidence y Neon

Reportes en Markdown y SQL con **Evidence de código abierto** (paquete `@evidence-dev/evidence`, sitio estático). Dos orígenes de datos:

| Origen | Para qué | Credenciales |
|---|---|---|
| `registro` | El registro de corridas del repositorio (`results/registro_corridas.csv`, copiado a `sources/registro/`) | Ninguna |
| `neon` | Una base PostgreSQL compartida en Neon (nivel gratuito), elegido: una rama por integrante | `.env` local o GitHub Secrets |

Estado (20-dic): probado con el origen `registro` y con `neon` (proyecto de Paul, rama `production` con 24 filas cargadas; cada integrante trabaja solo en su rama, Paul incluido; `npm run sources` sin error).
**Guía para el grupo (Neon propio, Neon de Paul y GitHub Pages): [ACCESO_NEON_Y_PAGES.md](ACCESO_NEON_Y_PAGES.md).**

> **Aviso sobre la plantilla oficial.** `npx degit evidence-dev/template` ya no trae el Evidence de código abierto: trae *Evidence Studio*
> (producto alojado, con `evidence login`, sintaxis `{% %}` y SQL de ClickHouse). Aquí se usa el paquete de código abierto de npm
> (`@evidence-dev/evidence` 40.x), que genera un sitio estático gratuito. Requiere `typescript` 5.4.2 exacto (lo pide Evidence).

## Requisitos

Node.js 18 o superior y npm. Python 3.11 o superior solo para los scripts de `etl/`.

## Usar los reportes sin Neon (con el CSV del repositorio)

```bash
cd reportes
npm install
cd .. && uv run python reportes/etl/generar_sitio.py && cd reportes   # registro, inventarios y páginas de estado, diagramas, resultados, informe y documentación
npm run sources:local                   # solo el origen registro
npm run dev                             # http://localhost:3000
```

## Conectar Neon

1. En neon.tech crea un proyecto (nivel gratuito) y copia los datos de *Connection details*.
2. Crea `.env` con `pbpaste | python3 etl/env_desde_url.py` (o `cp .env.example .env` y complétalo). El `.env` no se sube a git.
3. Carga el registro: `pip install -r etl/requirements.txt && python etl/cargar_registro_neon.py --rama <tu-rama>`.
4. `npm run sources` (corre los dos orígenes; `sources/neon/test_connection.sql` lista las tablas de `public`) y `npm run dev`.

### Ramas, para que los cuatro trabajen sin pisarse

- **Git:** una rama por integrante (`G3_PGE`, `G3_NCO`, ...) y una página propia en `pages/integrantes/<nombre>.md`: así los cambios no chocan.
- **Neon:** cada integrante (Paul incluido) usa solo su rama ya creada (`g3-pge`, `g3-oed`, `g3-nco`, `g3-rac`) con sus credenciales en el `.env`.
  `production` es la copia oficial que lee el sitio y se carga solo desde el CSV versionado, tras integrar el PR de corridas. Ver [ACCESO_NEON_Y_PAGES.md](ACCESO_NEON_Y_PAGES.md).

## Despliegue estático gratuito (GitHub Pages)

`deploy.yml.ejemplo` es un flujo de GitHub Actions que ejecuta `npm run sources` y `npm run build` y publica `build/` en GitHub Pages.
**No está activo** y no va en el repositorio del curso (`Borreguin/USFQ_Workshop2026`): ese repositorio es compartido por todos los grupos
y un flujo en su raíz correría para todos. Para usarlo:

1. Usa el repositorio de Paul `VirtualZen/MSDS_6004_ProyectoFinal` y copia allí esta carpeta (ver [ACCESO_NEON_Y_PAGES.md](ACCESO_NEON_Y_PAGES.md)).
2. Mueve el archivo a `.github/workflows/deploy.yml` y ajusta `working-directory`.
3. En *Settings → Secrets and variables → Actions* crea los secretos `EVIDENCE_SOURCE__neon__host`, `__database`, `__user`, `__password`, `__port` y `__ssl`.
4. En *Settings → Pages* elige *GitHub Actions*. Cada `push` a `main` publica el sitio con una URL pública.

Sin Neon, el flujo debe usar `npm run sources:local` y subir el CSV; la web se reconstruye igual.

## Estructura

```
reportes/
  etl/                  sincronizar_registro.py, cargar_registro_neon.py, requirements.txt
  sources/neon/         connection.yaml (credenciales por variables de entorno) y test_connection.sql
  sources/registro/     connection.yaml y registro_corridas.csv (copia)
  pages/                index.md, corridas.md y integrantes/<nombre>.md
  deploy.yml.ejemplo    flujo de Actions (no activo)
```

## Páginas generadas y publicación

`etl/generar_sitio.py` (desde `ProyectoFinal/`) escribe, a partir del repositorio, `sources/registro/` (registro e inventarios de golden sets y modelos), `static/docs/` y `static/img/` (documentación e imágenes) y las páginas `estado`, `diagramas`, `resultados`, `informe` y `documentacion`.
No se editan a mano ni se versionan (están en `.gitignore`); se regeneran con cada corrida orquestada (`evaluacion/orquestar_corrida.py`, flujo `panel_corridas` de Kestra).
Para publicar: `PAGES_REPO=/ruta/al/clon reportes/etl/publicar_pages.sh` (regenera, copia, hace commit y push; `--sin-push` solo comita).
