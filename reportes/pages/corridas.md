---
title: Corridas registradas
---

```sql corridas
select corrida, sistema, recuperador, modelo, ollama_digest,
       cast(n as integer) as n,
       cast(hit_at_k as double) as hit_at_k,
       cast(mrr as double) as mrr,
       cast(em_contiene as double) as em_contiene,
       cast(abstention_rate as double) as abstention_rate,
       cast(abstencion_indebida as double) as abstencion_indebida,
       cast(faithfulness_approx as double) as faithfulness_approx,
       commit
from registro.registro_corridas
order by corrida, sistema
```

<DataTable data={corridas} search=true rows=20>
  <Column id=corrida />
  <Column id=sistema />
  <Column id=recuperador />
  <Column id=hit_at_k fmt=num3 contentType=colorscale />
  <Column id=mrr fmt=num3 contentType=colorscale />
  <Column id=em_contiene fmt=num3 contentType=colorscale />
  <Column id=abstention_rate fmt=num3 contentType=colorscale />
  <Column id=faithfulness_approx fmt=num3 contentType=colorscale />
  <Column id=ollama_digest />
</DataTable>

El digest identifica los pesos exactos del modelo de Ollama; el `commit` identifica el código.
