"""Recuperación (similitud coseno) + generación con citas. Uso: python rag.py "pregunta" """
import json, re, sys
from pathlib import Path
import numpy as np
import ollama
from config import *

def embed(textos, prefijo=""):
    r = ollama.embed(model=EMBED_MODEL, input=[prefijo + t for t in textos])
    return np.array(r["embeddings"], dtype=np.float32)

def cargar_indice():
    chunks = json.loads(Path(INDEX_DIR, "chunks.json").read_text(encoding="utf-8"))
    emb = np.load(Path(INDEX_DIR, "embeddings.npy"))
    return chunks, emb

def ranking(pregunta, chunks, emb):
    """Devuelve TODOS los fragmentos ordenados por similitud coseno: [(score, chunk), ...]"""
    q = embed([pregunta], PREFIJO_CONSULTA)[0]
    sims = (emb @ q) / (np.linalg.norm(emb, axis=1) * np.linalg.norm(q) + 1e-9)
    orden = np.argsort(-sims)
    return [(float(sims[i]), chunks[i]) for i in orden]

def construir_prompt(pregunta, contexto):
    pasajes = "\n\n".join(
        f"[{c['id']}] (fuente: {c['fuente']})\n{c['texto']}"
        for _, c in contexto
    )
    return f"Pasajes:\n\n{pasajes}\n\nPregunta: {pregunta}"

def generar(pregunta, contexto):
    r = ollama.chat(
        model=CHAT_MODEL,
        options=OPCIONES_CHAT,
        messages=[
            {"role": "system", "content": INSTRUCCIONES},
            {"role": "user", "content": construir_prompt(pregunta, contexto)}
        ]
    )
    return r["message"]["content"].strip()

def extraer_citas(respuesta):
    return list(dict.fromkeys(re.findall(r"\[([A-Za-z0-9_]+-\d+)\]", respuesta)))

def responder(pregunta, contexto=None):
    """Si no se da contexto, se recuperan los k mejores. Devuelve un dict con todo lo necesario."""
    chunks, emb = cargar_indice()
    rank = ranking(pregunta, chunks, emb)

    if contexto is None:
        contexto = rank[:K]

    resp = generar(pregunta, contexto)
    citas = extraer_citas(resp)
    ids_ctx = [c["id"] for _, c in contexto]

    return {
        "pregunta": pregunta,
        "recuperados": [{"id": c["id"], "score": round(s, 4)} for s, c in contexto],
        "ranking_completo": [{"id": c["id"], "score": round(s, 4)} for s, c in rank],
        "respuesta": resp,
        "citas": citas,
        "citas_fuera_de_contexto": [x for x in citas if x not in ids_ctx],
        "abstuvo": FRASE_ABSTENCION.lower() in resp.lower(),
        "_contexto": contexto,
    }

def mostrar(res):
    print("\n=== PASAJES ENVIADOS AL MODELO ===")

    for s, c in res["_contexto"]:
        print(
            f"\n[{c['id']}] similitud={s:.3f} | "
            f"{c['doc']} / {c['seccion']}\n"
            f"fuente: {c['fuente']}\n{c['texto']}"
        )

    print("\n=== RESPUESTA ===\n" + res["respuesta"])
    print("\n=== CITAS ===", res["citas"] or "(ninguna)")

    if res["citas_fuera_de_contexto"]:
        print(
            "!! Citas que NO estaban en el contexto:",
            res["citas_fuera_de_contexto"]
        )

if __name__ == "__main__":
    if len(sys.argv) > 1:
        mostrar(responder(" ".join(sys.argv[1:])))
    else:
        while True:
            p = input("\nPregunta (vacío para salir): ").strip()
            if not p:
                break
            mostrar(responder(p))