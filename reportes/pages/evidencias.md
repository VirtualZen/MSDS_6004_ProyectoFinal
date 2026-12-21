---
title: Evidencias de Kestra y Neon
---

<!-- Generado por reportes/etl/generar_sitio.py: no editar a mano. -->

Generado el 21-12-2026 15:53. Capturas de las consolas reales (Kestra local y Neon), sin cadenas de conexión, contraseñas ni correos.
Cada captura es una fotografía del momento indicado; la fuente de verdad sigue siendo `results/registro_corridas.csv`.
Auditoría de herramientas: [AUDITORIA_HERRAMIENTAS](/docs/AUDITORIA_HERRAMIENTAS.html) · Trazabilidad: [TRAZABILIDAD_ARQUITECTURA](/docs/TRAZABILIDAD_ARQUITECTURA.html).

### Kestra: flujos del proyecto

Namespace `proyectofinal`: corrida_agente, corrida_completa, escenarios_herramientas y panel_corridas (los demás son tutoriales de Kestra).

![Kestra: flujos del proyecto](/img/evidencias/kestra_flujos.jpg)

### Kestra: ejecuciones

Captura del 21-dic (tarde), corrida post-entrega: `corrida_completa` (ocho corridas v4, 1 h 33 min), una repetición de `corrida_agente` (11 min 44 s) y la prueba previa de 3 preguntas, las tres en SUCCESS. Las corridas v4 de la entrega (21-dic, madrugada) se habían lanzado con `evaluacion/rutina_post_merge.sh`, sin pasar por Kestra; desde esta corrida todas pasan por Kestra.

![Kestra: ejecuciones](/img/evidencias/kestra_ejecuciones.jpg)

### Kestra: Gantt de corrida_completa

Ejecución post-entrega del 21-dic: una tarea (`corridas_v4`) con las ocho corridas v4, 1 h 33 min, SUCCESS.

![Kestra: Gantt de corrida_completa](/img/evidencias/kestra_gantt_corrida_completa.jpg)

### Neon: ramas del proyecto

Captura del 21-dic. Proyecto USFQ-MSDS: rama `production` (por defecto) y una rama por integrante (`g3-nco`, `g3-oed`, `g3-pge`, `g3-rac`). Cada quien carga el registro en su propia rama.

![Neon: ramas del proyecto](/img/evidencias/neon_ramas.jpg)

### Neon: consulta sobre registro_corridas (rama production)

`select count(*)` sobre `public.registro_corridas` en la rama `production` (captura del 21-dic, tras la corrida post-entrega): 75 filas y 45 corridas distintas, igual que las 75 filas de `results/registro_corridas.csv` (66 de la entrega más 9 de Kestra).

![Neon: consulta sobre registro_corridas (rama production)](/img/evidencias/neon_registro_sql.jpg)

