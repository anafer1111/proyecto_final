"""Divide los documentos de corpus/ por secciones, asigna IDs y calcula embeddings con Ollama."""
import json, re
from pathlib import Path
import numpy as np
from config import *
from rag import embed

def trocear(path: Path):
    titulo, fuente, secciones, actual = path.stem, "", [], None
    for ln in path.read_text(encoding="utf-8").splitlines():
        if ln.startswith("# "):
            titulo = ln[2:].strip()
        elif ln.lower().startswith("fuente:"):
            fuente = ln.split(":", 1)[1].strip()
        elif ln.startswith("## "):
            actual = {"seccion": ln[3:].strip(), "lineas": []}
            secciones.append(actual)
        elif actual is not None:
            actual["lineas"].append(ln)
    piezas = []
    for s in secciones:
        texto = "\n".join(s["lineas"]).strip()
        if not texto:
            continue
        if len(texto) <= MAX_CHARS:
            piezas.append((s["seccion"], texto))
        else:  # sección larga: dividir por párrafos
            buf = ""
            for p in re.split(r"\n\s*\n", texto):
                if buf and len(buf) + len(p) > MAX_CHARS:
                    piezas.append((s["seccion"], buf.strip())); buf = ""
                buf += p + "\n\n"
            if buf.strip():
                piezas.append((s["seccion"], buf.strip()))
    chunks = []
    for n, (sec, texto) in enumerate(piezas, 1):
        chunks.append({
            "id": f"{path.stem.upper()}-{n:02d}",
            "doc": titulo, "seccion": sec, "fuente": fuente, "archivo": path.name,
            "texto": f"{titulo} — {sec}\n{texto}",
        })
    return chunks

def main():
    chunks = []
    for p in sorted(Path(CORPUS_DIR).glob("*.md")):
        if p.name.startswith("_"):
            continue
        chunks += trocear(p)
    if not chunks:
        raise SystemExit("No hay documentos en corpus/ (ver README y corpus/_plantilla.md)")
    print(f"{len(chunks)} fragmentos. Calculando embeddings con {EMBED_MODEL}...")
    emb = embed([c["texto"] for c in chunks], PREFIJO_DOC)
    Path(INDEX_DIR).mkdir(exist_ok=True)
    Path(INDEX_DIR, "chunks.json").write_text(json.dumps(chunks, ensure_ascii=False, indent=2), encoding="utf-8")
    np.save(Path(INDEX_DIR, "embeddings.npy"), emb)
    for c in chunks:
        print(f"  {c['id']:<12} {c['doc'][:35]:<35} | {c['seccion'][:40]}")
    if len(chunks) <= K:
        print(f"\nAVISO: necesitas más fragmentos que K={K}.")

if __name__ == "__main__":
    main()
