# MSDS_6004_ProyectoFinal: paneles del Proyecto Final (Grupo 3)

Sitio estático con [Evidence](https://evidence.dev) sobre el registro de corridas del Proyecto Final de MSDS 6004 (USFQ).
Los datos vienen de una base PostgreSQL en Neon (rol de solo lectura) y se publican con GitHub Pages en
https://virtualzen.github.io/MSDS_6004_ProyectoFinal/

El código fuente del proyecto está en el repositorio del curso (`_Soluciones/Grupo3/ProyectoFinal/`); esta carpeta `reportes/` es una copia de
`ProyectoFinal/reportes/`. Cómo acceder a Neon, crear tu rama y actualizar el sitio: `reportes/ACCESO_NEON_Y_PAGES.md` en el repositorio del curso.

Local: `cd reportes && npm install && python3 etl/sincronizar_registro.py && npm run sources:local && npm run dev`.
