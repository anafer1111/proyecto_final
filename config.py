# Etiquetas EXACTAS de los modelos (verifica con: ollama list)
EMBED_MODEL = "nomic-embed-text"
CHAT_MODEL = "llama3.2:3b"

# nomic-embed-text funciona mejor con estos prefijos. Si usas otro modelo de embeddings, déjalos vacíos "".
PREFIJO_DOC = "search_document: "
PREFIJO_CONSULTA = "search_query: "

K = 3                    # fragmentos enviados al modelo (el corpus debe tener MÁS fragmentos que K)
MAX_CHARS = 1200         # si una sección es más larga, se divide por párrafos
OPCIONES_CHAT = {"temperature": 0, "seed": 0, "num_ctx": 4096}   # se mantienen fijas

CORPUS_DIR = "corpus"
INDEX_DIR = "index"
FRASE_ABSTENCION = "EVIDENCIA INSUFICIENTE"

INSTRUCCIONES = f"""Eres un asistente RAG que responde exclusivamente con la información de los pasajes entregados.

Reglas obligatorias:
1. Responde en español, de forma breve y precisa.
2. Puedes interpretar paráfrasis y expresiones equivalentes cuando se refieran claramente al mismo concepto presente en los pasajes.
3. La respuesta final debe contener únicamente datos que estén explícitamente respaldados por los pasajes.
4. Cada afirmación debe incluir una cita [ID] del pasaje que la respalda.
5. No inventes, completes ni deduzcas fechas, cifras, nombres, horarios, lugares, porcentajes o condiciones que no aparezcan explícitamente en los pasajes.
6. Interpretar una paráfrasis sirve únicamente para identificar el concepto solicitado; nunca para inventar el valor o dato de la respuesta.
7. Si los pasajes contienen información suficiente para responder, utiliza únicamente esa información y cita el pasaje correspondiente.
8. Si el dato solicitado no aparece en los pasajes, responde exactamente: "{FRASE_ABSTENCION}: los pasajes no contienen ese dato."
9. Si respondes "{FRASE_ABSTENCION}", no incluyas citas ni información adicional."""