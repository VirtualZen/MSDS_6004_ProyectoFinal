"""Genera, desde el repositorio, todo el material del sitio de reportes: documentación, estado, diagramas, resultados e informe.

Uso (desde ProyectoFinal/):  uv run python reportes/etl/generar_sitio.py
Se ejecuta solo al final de cada corrida orquestada (evaluacion/orquestar_corrida.py) y con reportes/etl/publicar_pages.sh.

Qué escribe (todo dentro de reportes/, nada se edita a mano):
  sources/registro/registro_corridas.csv   copia del registro de corridas
  sources/registro/inventario_golden.csv   qué golden sets existen y con qué sistemas se ejecutaron (sale del registro)
  sources/registro/inventario_modelos.csv  modelos y alternativas, con su estado y su evidencia
  static/docs/*.html y static/img/**       los .md de docs/ convertidos a HTML y sus imágenes
  pages/{estado,diagramas,resultados,informe,documentacion}.md   páginas de Evidence
Fuentes: results/registro_corridas.csv, golden_set/*.json, docs/*.md (PLAN, informe, CUMPLIMIENTO), docs/**/*.png|svg, git (ramas).
Los pendientes por integrante y los 14 requisitos se leen de docs/PLAN.md; si cambia el PLAN, cambia el sitio.
"""
from __future__ import annotations

import csv
import html
import json
import re
import shutil
import sys
import subprocess
from collections import defaultdict
from datetime import datetime
from pathlib import Path

from markdown_it import MarkdownIt

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "docs"))
from formato_informe import TAG as TAG_ENTREGA, permalink  # noqa: E402

RAIZ = Path(__file__).resolve().parents[2]          # ProyectoFinal/
SITIO = RAIZ / "reportes"
DOCS = RAIZ / "docs"
MD = MarkdownIt("commonmark").enable("table")


def base_path() -> str:
    """basePath del sitio: variable SITIO_BASE o `basePath` de reportes/evidence.config.yaml (vacío en local)."""
    import os
    if "SITIO_BASE" in os.environ:
        return os.environ["SITIO_BASE"].rstrip("/")
    m = re.search(r'basePath:\s*"?([^"\n]*)"?', (SITIO / "evidence.config.yaml").read_text(encoding="utf-8"))
    return (m.group(1).strip() if m else "").rstrip("/")

ROL_GOLDEN = {
    "golden_balanceado_96_v2.json": "afinación (banco oficial del grupo; contiene el de 60)",
    "golden_consolidado_60_v2.json": "afinación (subconjunto del de 96)",
    "golden_test_40_v2.json": "retenido (corrido una vez el 20-dic)",
    "golden_pruebas_v3.json": "retenido nuevo (20-dic, revisión por LLM, sin revisión humana)",
    "golden_pruebas_v4.json": "retenido nuevo (20-dic, sin multi-chunk)",
    "grupo3.json": "banco chico del Taller 2 (entrega) y comparación de LLM",
    "golden_balanceado_96.json": "versión v1 (reemplazada por v2)",
    "golden_consolidado_60.json": "versión v1 (reemplazada por v2)",
    "golden_test_40_v1.json": "versión v1 (reemplazada por v2)",
    "default.json": "ejemplo del Taller 2",
    "plantilla.json": "plantilla vacía",
}
EVIDENCIA_EXTRA = {
    "golden_balanceado_96_v2.json": "GLM-5.3-Flash con juez gpt-4.1-mini (results/post_mortem/entrega_glm); RAGAS con LLM en muestra; acuerdo humano-juez en 40",
    "golden_consolidado_60_v2.json": "GLM-5.3-Flash con juez gpt-4.1-mini; RAGAS con LLM en muestra de 10",
    "grupo3.json": "6 generadores (GLM, gpt-4.1-mini, claude-haiku-5-5, dos llama3.1 en 3 equipos) en results/comparacion_llm/grupo3_k5",
    "golden_test_40_v2.json": "tuning del 20-dic (3 configuraciones, generador y agente)",
    "golden_pruebas_v3.json": "tuning del 20-dic (3 configuraciones, generador y agente)",
    "golden_pruebas_v4.json": "tuning del 20-dic (3 configuraciones, generador y agente); en el registro solo está el agente híbrido",
}

EVIDENCIAS = [
    ("kestra_flujos.jpg", "Kestra: flujos del proyecto", "Namespace `proyectofinal`: corrida_agente, corrida_completa, escenarios_herramientas y panel_corridas (los demás son tutoriales de Kestra)."),
    ("kestra_ejecuciones.jpg", "Kestra: ejecuciones", "Captura del 21-dic (tarde), corrida post-entrega: `corrida_completa` (ocho corridas v4, 1 h 33 min), una repetición de `corrida_agente` (11 min 44 s) y la prueba previa de 3 preguntas, las tres en SUCCESS. Las corridas v4 de la entrega (21-dic, madrugada) se habían lanzado con `evaluacion/rutina_post_merge.sh`, sin pasar por Kestra; desde esta corrida todas pasan por Kestra."),
    ("kestra_gantt_corrida_completa.jpg", "Kestra: Gantt de corrida_completa", "Ejecución post-entrega del 21-dic: una tarea (`corridas_v4`) con las ocho corridas v4, 1 h 33 min, SUCCESS."),
    ("neon_ramas.jpg", "Neon: ramas del proyecto", "Captura del 21-dic. Proyecto USFQ-MSDS: rama `production` (por defecto) y una rama por integrante (`g3-nco`, `g3-oed`, `g3-pge`, `g3-rac`). Cada quien carga el registro en su propia rama."),
    ("neon_registro_sql.jpg", "Neon: consulta sobre registro_corridas (rama production)", "`select count(*)` sobre `public.registro_corridas` en la rama `production` (captura del 21-dic, tras la corrida post-entrega): 75 filas y 45 corridas distintas, igual que las 75 filas de `results/registro_corridas.csv` (66 de la entrega más 9 de Kestra)."),
]


MODELOS = [
    ("Generador", "qwen2.5:14b (Ollama, DGX, temperatura 0)", "oficial del proyecto", "ejecutado", "96, 60, test v2, v3, v4", "results/registro_corridas.csv"),
    ("Generador", "GLM-5.3-Flash (portal USFQ)", "generador del Taller 2 / entrega", "ejecutado", "grupo3, 60, 96", "results/post_mortem/entrega_glm; results/comparacion_llm/grupo3_k5"),
    ("Generador", "gpt-4.1-mini (OpenAI)", "alternativa y juez", "ejecutado", "grupo3 (generador); 96 y 60 (juez)", "results/comparacion_llm/grupo3_k5; results/post_mortem/juez_respuestas_openai"),
    ("Generador", "claude-haiku-5-5 (Anthropic)", "alternativa", "ejecutado solo en el banco chico", "grupo3", "results/comparacion_llm/grupo3_k5"),
    ("Generador", "incept5/llama3.1-claude (Ollama: metal, docker-cpu, dgx-v100)", "alternativa", "ejecutado solo en el banco chico", "grupo3", "results/comparacion_llm/grupo3_k5"),
    ("Generador", "GandalfBaum/llama3.1-claude3.7 (Ollama: metal, docker-cpu, dgx-v100)", "alternativa", "ejecutado solo en el banco chico", "grupo3", "results/comparacion_llm/grupo3_k5"),
    ("Generador", "Cohere", "alternativa", "recuperación (20-dic) y agente completo (21-dic, clave de prueba): Hit@5 0,972 / 0,979, latencia 8,2 s frente a 3,2 s", "96 y 60 v4", "results/post_mortem/cohere/resultados.md; docs/COMPARATIVA_V4.md; modules/retrieval/cohere_cliente.py; docs/AUDITORIA_HERRAMIENTAS.md"),
    ("Embeddings", "paraphrase-multilingual-MiniLM-L12-v2 (128 tokens)", "entregado", "ejecutado", "todos", "results/registro_corridas.csv"),
    ("Embeddings", "bge-m3", "alternativa del post mortem", "ejecutado solo en recuperación", "96 (72 con respuesta)", "results/post_mortem/embeddings/resultados.md"),
    ("Recuperación", "baseline vectorial (k = 5)", "entregado", "ejecutado", "todos", "results/registro_corridas.csv"),
    ("Recuperación", "híbrido BM25 + vectorial, RRF 0,7 / 0,3", "entregado", "ejecutado", "todos", "results/registro_corridas.csv"),
    ("Recuperación", "híbrido ajustado: overlap 30 %, RRF 0,5 / 0,5, prompt p1", "tuning del 20-dic (perfil ajustada)", "ejecutado", "96, test v2, v3, v4", "results/tuning_20dic/; docs/TUNING_20DIC.md"),
    ("Recuperación", "reranker cross-encoder/mmarco-mMiniLMv2-L12-H384-v1", "mejora del post mortem", "ejecutado fuera del registro", "grupo3, 60, 96 (GLM)", "results/post_mortem/entrega_glm/comparacion.md"),
    ("Agente", "LangGraph: rag_licencias, sql_tool, schema_explorer, data_analyst, viz_tool", "oficial", "ejecutado", "96, 60, test v2, v3, v4; escenarios E1 a E24", "results/registro_corridas.csv; results/tuning_20dic/agente"),
    ("Agente", "planes a1 y a2 del agente", "tuning del 20-dic", "ejecutado, no adoptado", "escenarios E1 a E24", "results/tuning_20dic/resumen_agente.md"),
    ("Juez / RAGAS", "gpt-4.1-mini (juez, revisor de bancos y RAGAS con LLM)", "evaluación", "ejecutado", "96, 60 (juez); v3, v4 (revisión); muestra de 10 (RAGAS)", "results/post_mortem/; results/ragas_muestra_10_consolidado_60_v2"),
    ("Juez / RAGAS", "RAGAS approx sin LLM (reglas R1 a R7)", "oficial", "ejecutado", "todos los del registro", "docs/arquitectura/08_REGLAS_RAGAS_APPROX.md"),
]


def leer_registro() -> list[dict]:
    with open(RAIZ / "results" / "registro_corridas.csv", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def esc(t: str) -> str:
    """Evidence interpreta { } y < en Markdown: se escapan en el texto que viene de otros archivos."""
    return t.replace("{", "&#123;").replace("}", "&#125;").replace("<", "&lt;")


def tabla_tras(texto: str, marcador: str) -> list[str]:
    lineas = texto.splitlines()
    for i, l in enumerate(lineas):
        if marcador in l:
            filas = []
            for m in lineas[i + 1:]:
                if m.startswith("|"):
                    filas.append(m)
                elif filas:
                    break
            return filas
    return []


def inventarios(registro: list[dict]) -> tuple[list[dict], list[dict]]:
    por_golden = defaultdict(list)
    for r in registro:
        por_golden[Path(r["golden"]).name].append(r)
    goldens = []
    for p in sorted((RAIZ / "golden_set").glob("*.json")):
        try:
            items = json.loads(p.read_text(encoding="utf-8"))
        except Exception:
            continue
        if not isinstance(items, list):
            continue
        filas = por_golden.get(p.name, [])
        tipos = defaultdict(int)
        for it in items:
            tipos[it.get("tipo", "?")] += 1
        goldens.append({
            "golden": p.name, "preguntas": len(items), "tipos": ", ".join(f"{k} {v}" for k, v in sorted(tipos.items())),
            "rol": ROL_GOLDEN.get(p.name, "sin clasificar"),
            "ejecutado_en_el_registro": "sí" if filas else "no",
            "sistemas": ", ".join(sorted({r["sistema"] for r in filas})) or "-",
            "modelos": ", ".join(sorted({r["modelo"] for r in filas})) or "-",
            "corridas": len({r["corrida"] for r in filas}),
            "ultima_fecha": max((r["fecha_utc"][:10] for r in filas), default="-"),
            "evidencia_adicional": EVIDENCIA_EXTRA.get(p.name, "-"),
        })
    modelos = [dict(zip(["componente", "modelo", "rol", "estado", "bancos", "evidencia"], m)) for m in MODELOS]
    return goldens, modelos


def escribir_csv(ruta: Path, filas: list[dict]) -> None:
    with open(ruta, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(filas[0]))
        w.writeheader()
        w.writerows(filas)


def convertir_docs() -> list[tuple[str, str]]:
    """docs/*.md (y los de subcarpetas de primer nivel indicadas) -> static/docs/*.html. Devuelve (archivo, título)."""
    destino = SITIO / "static" / "docs"
    if destino.exists():
        shutil.rmtree(destino)
    destino.mkdir(parents=True)
    img = SITIO / "static" / "img"
    if img.exists():
        shutil.rmtree(img)
    for p in list(DOCS.rglob("*.png")) + list(DOCS.rglob("*.svg")):
        t = img / p.relative_to(DOCS)
        t.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(p, t)
    fuentes = sorted(DOCS.glob("*.md"))
    nombres = {p.name for p in fuentes}
    base = base_path()
    salida = []
    estilo = ("body{font-family:system-ui,sans-serif;max-width:60rem;margin:2rem auto;padding:0 1rem;line-height:1.5}"
              "table{border-collapse:collapse}td,th{border:1px solid #ccc;padding:.25rem .5rem}pre{background:#f4f4f4;padding:.6rem;overflow:auto}"
              "img{max-width:100%}code{background:#f4f4f4}")
    for p in fuentes:
        texto = p.read_text(encoding="utf-8")
        titulo = next((l.lstrip("# ").strip() for l in texto.splitlines() if l.startswith("#")), p.stem)
        cuerpo = MD.render(re.sub(r"\{width=\d+%\}", "", texto))  # atributos de imagen de pandoc: no aplican aquí
        cuerpo = re.sub(r'href="([^":#]+\.md)(#[^"]*)?"', lambda m: f'href="{Path(m.group(1)).name[:-3]}.html{m.group(2) or ""}"'
                        if Path(m.group(1)).name in nombres else m.group(0), cuerpo)
        cuerpo = re.sub(r'src="(?!http)([^"]+)"', lambda m: f'src="{base}/img/{m.group(1).replace("../", "")}"', cuerpo)
        (destino / f"{p.stem}.html").write_text(
            f'<!doctype html><meta charset="utf-8"><title>{html.escape(titulo)}</title><style>{estilo}</style>'
            f'<p><a href="{base}/documentacion/">&larr; Documentación</a></p>{cuerpo}', encoding="utf-8")
        salida.append((p.stem, titulo))
    return salida


def estado_ramas() -> list[str]:
    filas = ["| Rama | Detrás de `G3` | Adelante de `G3` | Último commit |", "|---|---:|---:|---|"]
    for b in ("G3_OED", "G3_NCO", "G3_RAC", "G3_PGE"):
        try:
            g = lambda *a: subprocess.run(["git", *a], cwd=RAIZ, capture_output=True, text=True, check=True).stdout.strip()
            atras = g("rev-list", "--count", f"origin/{b}..origin/G3")
            adel = g("rev-list", "--count", f"origin/G3..origin/{b}")
            ult = g("log", "-1", "--format=%ad %s", "--date=format:%d-%m %H:%M", f"origin/{b}")[:80]
            filas.append(f"| `{b}` | {atras} | {adel} | {esc(ult)} |")
        except Exception:
            filas.append(f"| `{b}` | n/d | n/d | git no disponible al generar |")
    if all("n/d" in f for f in filas[2:]):  # p. ej. dentro del contenedor de Kestra: se conserva la tabla anterior
        previa = SITIO / "pages" / "estado.md"
        if previa.exists():
            m = re.search(r"(\| Rama \|.*?)\n\n", previa.read_text(encoding="utf-8"), re.S)
            if m:
                return m.group(1).splitlines()
    return filas


def pagina(nombre: str, titulo: str, cuerpo: str) -> None:
    (SITIO / "pages" / f"{nombre}.md").write_text(f"---\ntitle: {titulo}\n---\n\n<!-- Generado por reportes/etl/generar_sitio.py: no editar a mano. -->\n\n{cuerpo}\n", encoding="utf-8")


def main() -> None:
    ahora = datetime.now().strftime("%d-%m-%Y %H:%M")
    registro = leer_registro()
    shutil.copyfile(RAIZ / "results" / "registro_corridas.csv", SITIO / "sources" / "registro" / "registro_corridas.csv")
    goldens, modelos = inventarios(registro)
    escribir_csv(SITIO / "sources" / "registro" / "inventario_golden.csv", goldens)
    escribir_csv(SITIO / "sources" / "registro" / "inventario_modelos.csv", modelos)
    docs = convertir_docs()
    plan = (DOCS / "PLAN.md").read_text(encoding="utf-8")
    informe = (DOCS / "Informe_ProyectoFinal_Grupo3.md").read_text(encoding="utf-8")

    # Estado y pendientes
    pend = tabla_tras(plan, "### Pendientes por integrante")
    req = tabla_tras(plan, "cumplidos, ")
    resumen_req = next((l for l in plan.splitlines() if "cumplidos," in l), "")
    m_ = re.search(r"\*\*[^*]*cumplidos[^*]*\*\*", resumen_req)
    resumen_texto = m_.group(0) if m_ else ""
    pagina("estado", "Estado y pendientes", f"""Generado el {ahora} desde `docs/PLAN.md` y git. Si cambia el plan o las ramas, se regenera con cada corrida.

## Pendientes por integrante

{esc(chr(10).join(pend))}

## Requisitos oficiales

{esc(resumen_texto)}

{esc(chr(10).join(req))}

## Estado de las ramas

{chr(10).join(estado_ramas())}

«Detrás de `G3`» cuenta los commits de `G3` que la rama no tiene; una rama sin commits propios y muy detrás no tiene avance visible en el remoto.

Detalle: [PLAN](/docs/PLAN.html) · [Cumplimiento y evidencias](/docs/CUMPLIMIENTO_Y_EVIDENCIAS.html) · [Diagramas](/diagramas/)
""")

    # Diagramas
    def img(ruta: str, alt: str) -> str:
        return f"![{alt}](/img/{ruta}.png)\n\n[SVG](/img/{ruta}.svg) · [PNG](/img/{ruta}.png)\n"
    arq = sorted((DOCS / "arquitectura" / "img").glob("*.png"))
    pagina("diagramas", "Diagramas", f"""Generado el {ahora}. Cada diagrama parte de un `.mmd` (texto) y se genera en PNG y SVG; ver [DIAGRAMAS_PF](/docs/DIAGRAMAS_PF.html).

## Dependencias de implementación

{img("dependencias_PF/dependencias_PF", "Dependencias")}
## Estado por integrante

{img("dependencias_PF/estado_PF", "Estado por integrante")}
## Flujo de ramas

{img("flujo_ramas_PF/flujo_ramas_PF", "Flujo de ramas")}
## Arquitectura y proceso de evaluación

""" + "\n".join(f"![{p.stem}](/img/arquitectura/img/{p.name})\n" for p in arq))

    # Evidencias (capturas de Kestra y Neon, tomadas por el equipo en sus consolas)
    destino_ev = SITIO / "static" / "img" / "evidencias"
    destino_ev.mkdir(parents=True, exist_ok=True)
    fuente_ev = RAIZ / "reportes" / "evidencias"
    bloques = []
    for nombre, titulo_ev, texto_ev in EVIDENCIAS:
        f = fuente_ev / nombre
        if f.exists():
            shutil.copyfile(f, destino_ev / nombre)
            bloques.append(f"### {titulo_ev}\n\n{texto_ev}\n\n![{titulo_ev}](/img/evidencias/{nombre})\n")
    pagina("evidencias", "Evidencias de Kestra y Neon", f"""Generado el {ahora}. Capturas de las consolas reales (Kestra local y Neon), sin cadenas de conexión, contraseñas ni correos.
Cada captura es una fotografía del momento indicado; la fuente de verdad sigue siendo `results/registro_corridas.csv`.
Auditoría de herramientas: [AUDITORIA_HERRAMIENTAS](/docs/AUDITORIA_HERRAMIENTAS.html) · Trazabilidad: [TRAZABILIDAD_ARQUITECTURA](/docs/TRAZABILIDAD_ARQUITECTURA.html).

""" + "\n".join(bloques))

    # Resultados
    pagina("resultados", "Resultados, golden sets y modelos", f"""Generado el {ahora}. Todo sale de `results/registro_corridas.csv` y de los inventarios derivados.

## Golden sets: cuáles están ejecutados

```sql goldens
select * from registro.inventario_golden order by ejecutado_en_el_registro desc, preguntas desc
```

<DataTable data=&#123;goldens&#125; rows=15>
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

<DataTable data=&#123;modelos&#125; rows=20 search=true>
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

<BarChart data=&#123;hit&#125; x=banco y=hit_at_5 series=sistema type=grouped yMax=1 title="Hit@5" />

<DataTable data=&#123;hit&#125; rows=20 search=true>
  <Column id=banco />
  <Column id=sistema />
  <Column id=hit_at_5 fmt=num3 contentType=colorscale />
  <Column id=mrr fmt=num3 contentType=colorscale />
  <Column id=abstencion fmt=num3 contentType=colorscale />
  <Column id=fidelidad fmt=num3 contentType=colorscale />
  <Column id=corrida />
</DataTable>

Las corridas del tuning (perfil entregada frente a ajustada) están en [TUNING_20DIC](/docs/TUNING_20DIC.html); el detalle completo por corrida, en [Corridas](/corridas/).
""".replace("&#123;", "{").replace("&#125;", "}"))

    # Informe
    secciones, actual = [], None
    for l in informe.splitlines():
        if l.startswith("## "):
            actual = {"titulo": l[3:].strip(), "personal": 0, "pendiente": 0}
            secciones.append(actual)
        elif actual is not None:
            actual["personal"] += l.count("[PERSONAL]")
            actual["pendiente"] += l.lower().count("pendiente")
    filas = ["| Sección del informe | Marcadores [PERSONAL] por escribir | Menciones de «pendiente» |", "|---|---:|---:|"]
    filas += [f"| {esc(s['titulo'])} | {s['personal']} | {s['pendiente']} |" for s in secciones]
    pagina("informe", "Informe", f"""Generado el {ahora}. Informe completo: [informe](/docs/Informe_ProyectoFinal_Grupo3.html). Entregables fijos en el tag `{TAG_ENTREGA}` de GitHub: [informe en PDF]({permalink("docs/Informe_ProyectoFinal_Grupo3.pdf")}) · [presentación en PDF]({permalink("docs/presentacion/Presentacion_Final_Grupo3.pdf")}) · [reflexiones]({permalink("docs/reflexiones/")}).

Los marcadores **[PERSONAL]** son análisis, reflexiones y conclusiones que escribe cada integrante en su voz; la IA no los redacta.

{chr(10).join(filas)}

Total por escribir: **{sum(s['personal'] for s in secciones)}** marcadores. Requisitos y evidencias: [Cumplimiento](/docs/CUMPLIMIENTO_Y_EVIDENCIAS.html) · [Estado](/estado/).
""")

    # Documentación
    lista = "\n".join(f"- [{esc(t)}](/docs/{n}.html)" for n, t in docs)
    pagina("documentacion", "Documentación", f"""Generado el {ahora}: los `.md` de `docs/` convertidos a HTML ({len(docs)} documentos). Se regenera con cada corrida.

{lista}

Estado y pendientes: [Estado](/estado/) · Diagramas: [Diagramas](/diagramas/) · Resultados: [Resultados](/resultados/) · Informe: [Informe](/informe/)
""")
    print(f"sitio generado: {len(docs)} documentos, {len(goldens)} golden sets, {len(modelos)} modelos/alternativas, {len(registro)} corridas")


if __name__ == "__main__":
    main()
