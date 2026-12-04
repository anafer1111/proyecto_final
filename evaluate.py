"""Corre las 8 pruebas y guarda resultados.
   python evaluate.py            -> ejecuta y escribe results/evaluacion.json y .md
   python evaluate.py --resumen  -> calcula los 3 conteos (después de llenar 'correcta' y 'abstencion_apropiada' a mano)"""
import json, sys
from pathlib import Path
from rag import responder

RES = Path("results/evaluacion.json")

def correr():
    preguntas = json.loads(Path("eval/preguntas.json").read_text(encoding="utf-8"))
    salida = []
    for q in preguntas:
        r = responder(q["pregunta"])
        ids_rec = [x["id"] for x in r["recuperados"]]
        esperados = q.get("ids_esperados", [])
        if q["respondible"]:
            recuperada = all(e in ids_rec for e in esperados)
            diag = "OK recuperación (revisar generación a mano)" if recuperada else "FALLO DE RECUPERACIÓN"
        else:
            recuperada = None
            diag = "Abstención apropiada" if r["abstuvo"] else "FALLO DE ABSTENCIÓN (respondió sin evidencia)"
        salida.append({
            "id": q["id"], "tipo": q["tipo"], "pregunta": q["pregunta"], "respondible": q["respondible"],
            "respuesta_esperada": q.get("respuesta_esperada", ""), "ids_esperados": esperados,
            "ids_recuperados": ids_rec, "evidencia_recuperada": recuperada,
            "respuesta_real": r["respuesta"], "citas": r["citas"],
            "citas_fuera_de_contexto": r["citas_fuera_de_contexto"], "abstuvo": r["abstuvo"],
            "diagnostico_auto": diag,
            "correcta": None,              # <- LLENAR A MANO (true/false): ¿dato correcto y citas que sí sostienen la afirmación?
            "abstencion_apropiada": r["abstuvo"] if not q["respondible"] else None,
            "diagnostico_final": "",       # <- LLENAR A MANO: recuperación / generación / abstención / sin fallo
        })
        print(f"{q['id']}: {diag}")
    Path("results").mkdir(exist_ok=True)
    RES.write_text(json.dumps(salida, ensure_ascii=False, indent=2), encoding="utf-8")
    md = ["| ID | Pregunta | Esperada (fuente) | IDs recuperados | Respuesta real (citas) | Diagnóstico |", "|---|---|---|---|---|---|"]
    for s in salida:
        md.append(f"| {s['id']} | {s['pregunta']} | {s['respuesta_esperada']} ({', '.join(s['ids_esperados'])}) | "
                  f"{', '.join(s['ids_recuperados'])} | {s['respuesta_real'].replace(chr(10), ' ')} | {s['diagnostico_auto']} |")
    Path("results/evaluacion.md").write_text("\n".join(md), encoding="utf-8")

def resumen():
    d = json.loads(RES.read_text(encoding="utf-8"))
    resp = [x for x in d if x["respondible"]]
    nor = [x for x in d if not x["respondible"]]
    print(f"Evidencia recuperada:           {sum(bool(x['evidencia_recuperada']) for x in resp)} de {len(resp)}")
    print(f"Correctas y respaldadas:        {sum(x['correcta'] is True for x in resp)} de {len(resp)}")
    print(f"Abstenciones apropiadas:        {sum(bool(x['abstencion_apropiada']) for x in nor)} de {len(nor)}")

if __name__ == "__main__":
    resumen() if "--resumen" in sys.argv else correr()
