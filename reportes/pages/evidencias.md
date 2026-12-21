---
title: Evidencias de Kestra y Neon
---

<!-- Generado por reportes/etl/generar_sitio.py: no editar a mano. -->

Generado el 21-12-2026 13:27. Capturas de las consolas reales (Kestra local y Neon), sin cadenas de conexión, contraseñas ni correos.
Cada captura es una fotografía del momento indicado; la fuente de verdad sigue siendo `results/registro_corridas.csv`.
Auditoría de herramientas: [AUDITORIA_HERRAMIENTAS](/docs/AUDITORIA_HERRAMIENTAS.html) · Trazabilidad: [TRAZABILIDAD_ARQUITECTURA](/docs/TRAZABILIDAD_ARQUITECTURA.html).

### Kestra: flujos del proyecto

Namespace `proyectofinal`: corrida_agente, corrida_completa, escenarios_herramientas y panel_corridas (los demás son tutoriales de Kestra).

![Kestra: flujos del proyecto](/img/evidencias/kestra_flujos.jpg)

### Kestra: ejecuciones

Captura del 21-dic: las cinco ejecuciones de Kestra son del 19 y 20 de diciembre (las dos fallidas de corrida_agente son intentos previos). Las corridas v4 del 21-dic se lanzaron con `evaluacion/rutina_post_merge.sh`, no desde Kestra, por eso no hay ejecuciones nuevas.

![Kestra: ejecuciones](/img/evidencias/kestra_ejecuciones.jpg)

### Kestra: Gantt de corrida_completa

Ejecución exitosa de 19 min 15 s (tarea de las cuatro corridas).

![Kestra: Gantt de corrida_completa](/img/evidencias/kestra_gantt_corrida_completa.jpg)

### Neon: ramas del proyecto

Captura del 21-dic. Proyecto USFQ-MSDS: rama `production` (por defecto) y una rama por integrante (`g3-nco`, `g3-oed`, `g3-pge`, `g3-rac`). Cada quien carga el registro en su propia rama.

![Neon: ramas del proyecto](/img/evidencias/neon_ramas.jpg)

### Neon: consulta sobre registro_corridas (rama production)

`select count(*)` sobre `public.registro_corridas` en la rama `production` (captura del 21-dic): 66 filas y 36 corridas distintas, igual que las 66 filas de `results/registro_corridas.csv`.

![Neon: consulta sobre registro_corridas (rama production)](/img/evidencias/neon_registro_sql.jpg)

