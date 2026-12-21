---
title: Proyecto Final - Agente y evaluación RAG (Grupo 3)
---

**MSDS 6004, Maestría en Data Science, USFQ.** Integrantes: Edwin Ortega, Nataly Cuichán, Ronnie Almeida y Paul Gomez Ehmig.

## Resumen ejecutivo

Se compara el baseline del Taller 2 (recuperación vectorial) con un agente LangGraph que usa la recuperación como una herramienta,
sobre el mismo golden fijo. Cada corrida deja registrados el modelo de Ollama, el golden, el índice y el commit.
Las cifras salen de `results/registro_corridas.csv` del repositorio (origen `registro`, sin credenciales).

```sql ultima
select * from registro.registro_corridas where corrida like '20dic_balanceado_96%'
```

```sql por_sistema
select sistema,
       cast(hit_at_k as double) as hit_at_5,
       cast(mrr as double) as mrr,
       cast(abstention_rate as double) as abstention_rate,
       cast(faithfulness_approx as double) as faithfulness
from registro.registro_corridas
where corrida like '20dic_balanceado_96%'
order by sistema
```

<BigValue data={por_sistema.filter(d => d.sistema === 'baseline')} value=hit_at_5 title="Hit@5 baseline (golden 96)" fmt=pct1 />
<BigValue data={por_sistema.filter(d => d.sistema === 'agente')} value=hit_at_5 title="Hit@5 agente" fmt=pct1 />
<BigValue data={por_sistema.filter(d => d.sistema === 'agente')} value=abstention_rate title="Abstention Rate del agente" fmt=pct1 />

<BarChart data={por_sistema} x=sistema y={['hit_at_5','mrr','faithfulness']} type=grouped title="Golden de 96 preguntas" yMax=1 />

Detalle por corrida en [Corridas](/corridas). Una página por integrante en `pages/integrantes/`.

Más: [Estado y pendientes](/estado) · [Diagramas](/diagramas) · [Resultados, golden sets y modelos](/resultados) · [Evidencias de Kestra y Neon](/evidencias) · [Informe](/informe) · [Documentación](/documentacion). Estas páginas se generan desde el repositorio con cada corrida.

<!--
Referencia de componentes interactivos para el equipo (descomentar y adaptar):

<Dropdown name=golden data={ultima} value=golden title="Golden" />
<DateRange name=periodo data={ultima} dates=fecha_utc title="Periodo" />

Consulta que usa los filtros:
select * from registro.registro_corridas where golden = '${inputs.golden.value}'
-->
