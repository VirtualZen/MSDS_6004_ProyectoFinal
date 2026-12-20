---
title: Resultados, golden sets y modelos
---

<!-- Generado por reportes/etl/generar_sitio.py: no editar a mano. -->

Generado el 20-12-2026 09:46. Todo sale de `results/registro_corridas.csv` y de los inventarios derivados.

## Golden sets: cuáles están ejecutados

```sql goldens
select * from registro.inventario_golden order by ejecutado_en_el_registro desc, preguntas desc
```

<DataTable data={goldens} rows=15>
  <Column id=golden />
  <Column id=preguntas />
  <Column id=rol />
  <Column id=ejecutado_en_el_registro title="En el registro" />
  <Column id=sistemas />
  <Column id=corridas />
  <Column id=ultima_fecha title="Última" />
  <Column id=evidencia_adicional title="Otra evidencia" />
</DataTable>

## Modelos y alternativas

```sql modelos
select * from registro.inventario_modelos
```

<DataTable data={modelos} rows=20 search=true>
  <Column id=componente />
  <Column id=modelo />
  <Column id=rol />
  <Column id=estado />
  <Column id=bancos />
  <Column id=evidencia />
</DataTable>

## Hit@5 por banco y sistema

```sql hit
select replace(replace(golden, 'golden_set/', ''), '.json', '') as banco, sistema,
       cast(hit_at_k as double) as hit_at_5, cast(mrr as double) as mrr,
       cast(abstention_rate as double) as abstencion, cast(faithfulness_approx as double) as fidelidad,
       corrida
from registro.registro_corridas
where sistema in ('baseline', 'hibrido', 'agente_hibrido', 'agente_hybrid', 'agente_baseline')
order by banco, sistema
```

<BarChart data={hit} x=banco y=hit_at_5 series=sistema type=grouped yMax=1 title="Hit@5" />

<DataTable data={hit} rows=20 search=true>
  <Column id=banco />
  <Column id=sistema />
  <Column id=hit_at_5 fmt=num3 contentType=colorscale />
  <Column id=mrr fmt=num3 contentType=colorscale />
  <Column id=abstencion fmt=num3 contentType=colorscale />
  <Column id=fidelidad fmt=num3 contentType=colorscale />
  <Column id=corrida />
</DataTable>

Las corridas del tuning (perfil entregada frente a ajustada) están en [TUNING_20DIC](../docs/TUNING_20DIC.html); el detalle completo por corrida, en [Corridas](../corridas/).

