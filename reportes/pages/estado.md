---
title: Estado y pendientes
---

<!-- Generado por reportes/etl/generar_sitio.py: no editar a mano. -->

Generado el 20-12-2026 09:46 desde `docs/PLAN.md` y git. Si cambia el plan o las ramas, se regenera con cada corrida.

## Pendientes por integrante

| Integrante | Pendiente | Plazo |
|---|---|---|
| **Paul** | Escribir su análisis de los casos (incluidos 93 a 96, ya verificados) y sus reflexiones; segundo revisor (`revision_revisor2.csv`, en blanco); decidir con el grupo el perfil por defecto (entregada o ajustada) y revisar a mano una muestra de v3 y v4; armar el PDF y entregar; conclusión PreTaller a Taller | Casos y reflexiones: dom 20 noche; PDF y entrega: lun 21 noche |
| **Nataly** | Análisis de los fallos, con Paul; informe en la plantilla; sus reflexiones; revisar la nueva R6 contra su acuerdo humano-juez | Dom 20 noche |
| **Edwin** | Ingesta idempotente (`uuid5`) y una colección por configuración (lo del manifiesto ya existe); regresión del Taller 3; script de armado del PDF; `consulta_estructurada` (opcional); sus reflexiones | Integración: dom 20, 14:00 |
| **Ronnie** | Guardrail o umbral de abstención (flag apagado); guion y diapositivas; revisión de texto artificial; sus reflexiones | Integración: dom 20, 14:00; revisión: lun 21, 19:00 |
| **Todos** | Reflexiones y conclusiones, cada uno en su voz; confirmar presencia y tareas ("tomo E_ / R_" o "no puedo") | Dom 20, 12:00 para confirmar |

## Requisitos oficiales

**10 de 14 cumplidos, 2 parciales, 2 pendientes.**

| # | Requisito | Estado |
|---|---|---|
| 1 | Baseline del Taller 2 reutilizado sin cambios | Cumplido |
| 2 | Agente LangGraph | Cumplido (`agente/`) |
| 3 | Tool calling con la recuperación como herramienta | Cumplido (`rag_licencias`) |
| 4 | Mismo golden fijo y sin reanotar para todos los sistemas | Cumplido (golden 96 y 60); el golden común entre grupos sigue en discusión |
| 5 | Hit Rate@k y MRR | Cumplido |
| 6 | Exact Match | Cumplido (estricto y contiene) |
| 7 | Abstention Rate | Cumplido |
| 8 | RAGAS approx sin juez LLM | Cumplido (R1 a R7) |
| 9 | Trazas mínimas por pregunta | Cumplido (con `llamadas_rag` de cada llamada) |
| 10 | Comparativa baseline contra propuesta, global y por tipo | Cumplido (`results/oficial_20dic_*`) |
| 11 | Análisis de 3 fallos del baseline y 3 casos del agente | **Parcial**: datos y casos hechos; falta el análisis personal |
| 12 | Informe en la plantilla del profesor | **Parcial**: borrador con cifras; faltan reflexiones y conclusiones de cada uno |
| 13 | PDF del informe y rama para la entrega en D2L | Pendiente (meta lunes 21 noche; límite martes 22 23:59) |
| 14 | Distribución de tareas y reflexiones de cada integrante | Pendiente |

## Estado de las ramas

| Rama | Detrás de `G3` | Adelante de `G3` | Último commit |
|---|---:|---:|---|
| `G3_OED` | 141 | 0 | 16-12 19:04 Grupo3 [Rol 1 - Ajustes informe T3]: pasos P3, periodo real, tarifa  |
| `G3_NCO` | 25 | 0 | 19-12 21:54 Grupo3 [PF Rol 3]: R6 de RAGAS approx, abstención solo si la respues |
| `G3_RAC` | 164 | 0 | 15-12 19:07 T3 R4: seccion con la corrida definitiva (5 repeticiones, verificada |
| `G3_PGE` | 1 | 0 | 20-12 09:32 Proyecto Final: plan, prompts y documentación del 20-dic (tuning, Ne |

«Detrás de `G3`» cuenta los commits de `G3` que la rama no tiene; una rama sin commits propios y muy detrás no tiene avance visible en el remoto.

Detalle: [PLAN](../docs/PLAN.html) · [Cumplimiento y evidencias](../docs/CUMPLIMIENTO_Y_EVIDENCIAS.html) · [Diagramas](../diagramas/)

