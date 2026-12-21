---
title: Evidencias de Kestra y Neon
---

<!-- Generado por reportes/etl/generar_sitio.py: no editar a mano. -->

Generado el 20-12-2026 21:19. Capturas de las consolas reales (Kestra local y Neon), sin cadenas de conexión, contraseñas ni correos.
Cada captura es una fotografía del momento indicado; la fuente de verdad sigue siendo `results/registro_corridas.csv`.
Auditoría de herramientas: [AUDITORIA_HERRAMIENTAS](/docs/AUDITORIA_HERRAMIENTAS.html) · Trazabilidad: [TRAZABILIDAD_ARQUITECTURA](/docs/TRAZABILIDAD_ARQUITECTURA.html).

### Kestra: flujos del proyecto

Namespace `proyectofinal`: corrida_agente, corrida_completa, escenarios_herramientas y panel_corridas (los demás son tutoriales de Kestra).

![Kestra: flujos del proyecto](/img/evidencias/kestra_flujos.jpg)

### Kestra: ejecuciones

Ejecuciones del 19 y 20 de diciembre; las dos fallidas de corrida_agente son intentos previos, la tercera terminó en éxito.

![Kestra: ejecuciones](/img/evidencias/kestra_ejecuciones.jpg)

### Kestra: Gantt de corrida_completa

Ejecución exitosa de 19 min 15 s (tarea de las cuatro corridas).

![Kestra: Gantt de corrida_completa](/img/evidencias/kestra_gantt_corrida_completa.jpg)

### Neon: ramas del proyecto

Proyecto USFQ-MSDS: rama `production` (por defecto) y una rama por integrante (`g3-nco`, `g3-oed`, `g3-pge`, `g3-rac`). Cada quien carga el registro en su propia rama.

![Neon: ramas del proyecto](/img/evidencias/neon_ramas.jpg)

### Neon: consulta sobre registro_corridas (rama g3-pge)

`select count(*)` sobre `public.registro_corridas`: 50 filas y 20 corridas (captura previa a las corridas del PR #242). Con ellas `production` y `g3-pge` quedaron en 54 filas y 24 corridas, igual que `results/registro_corridas.csv`; `production` se actualiza tras cada tanda de corridas.

![Neon: consulta sobre registro_corridas (rama g3-pge)](/img/evidencias/neon_registro_sql.jpg)

