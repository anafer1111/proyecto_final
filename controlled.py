"""Prueba controlada. Uso: python controlled.py P1
   A) contexto = fragmentos con la evidencia + distractores
   B) mismos distractores, SIN los fragmentos que revelan el dato
   Misma pregunta, modelo, opciones e instrucciones. Guarda ambas salidas."""
import json, sys
from pathlib import Path
from config import K
from rag import cargar_indice, ranking, responder

qid = sys.argv[1]
extra_quitar = sys.argv[2:]    # opcional: IDs adicionales que también revelen el dato
q = next(x for x in json.loads(Path("eval/preguntas.json").read_text(encoding="utf-8")) if x["id"] == qid)
chunks, emb = cargar_indice()
rank = ranking(q["pregunta"], chunks, emb)
quitar = set(q["ids_esperados"]) | set(extra_quitar)

evidencia = [(s, c) for s, c in rank if c["id"] in q["ids_esperados"]]
distractores = [(s, c) for s, c in rank if c["id"] not in quitar][: max(K - len(evidencia), 1)]

salidas = {}
for nombre, ctx in [("con_evidencia", evidencia + distractores), ("sin_evidencia", distractores)]:
    r = responder(q["pregunta"], contexto=ctx)
    salidas[nombre] = {"contexto_ids": [c["id"] for _, c in ctx], "respuesta": r["respuesta"],
                       "citas": r["citas"], "abstuvo": r["abstuvo"]}
    print(f"\n##### {nombre} | contexto: {salidas[nombre]['contexto_ids']}\n{r['respuesta']}\nCitas: {r['citas']}")

Path("results").mkdir(exist_ok=True)
Path(f"results/controlada_{qid}.json").write_text(json.dumps(
    {"pregunta": q["pregunta"], "respuesta_esperada": q["respuesta_esperada"], **salidas,
     "nota": "Si sin_evidencia coincide con la esperada y no se abstuvo => afirmación sin respaldo."},
    ensure_ascii=False, indent=2), encoding="utf-8")
