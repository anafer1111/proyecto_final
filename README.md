# Asistente RAG local (Python + Ollama)

## 1. Instalación
```bash
ollama pull nomic-embed-text
ollama pull llama3.2:3b
ollama list                      # confirma las etiquetas exactas y ajústalas en config.py
python -m venv venv && source venv/bin/activate     # Windows: venv\Scripts\activate
pip install -r requirements.txt
```
Modelos usados: embeddings `nomic-embed-text`, chat `llama3.2:3b` (opciones: temperature=0, seed=0, num_ctx=4096).

## 2. Corpus
Coloca de 3 a 10 archivos `.md` en `corpus/` siguiendo `corpus/_plantilla.md`
(`# título`, `fuente: ...`, y una `## sección` por artículo/apartado).
IDs: `NOMBREARCHIVO-NN` (ej. `REG-03`).

## 3. Uso
```bash
python indexar.py                         # divide, asigna IDs y calcula embeddings
python rag.py "¿tu pregunta?"             # muestra pasajes enviados, respuesta y citas
python evaluate.py                        # corre las 8 pruebas -> results/evaluacion.json/.md
# llena 'correcta' y 'diagnostico_final' en results/evaluacion.json, luego:
python evaluate.py --resumen              # los 3 conteos
python controlled.py P3                   # prueba controlada -> results/controlada_P3.json
```

## 4. Resultados y reflexión

4. Resultados y reflexión

Para hacer el proyecto usé 5 documentos. Los dividí en diferentes partes para que el programa no tuviera que buscar la información en todo el documento al mismo tiempo y no fuera más difícil. Al final quedaron 60 fragmentos y cada uno tiene su propio ID para poder saber de qué parte salió la información.

Los resultados finales fueron:

- Evidencia recuperada: 4 de 5.
- Respuestas correctas y respaldadas: 2 de 5.
- Abstenciones apropiadas: 3 de 3.

Uno de los problemas que tuve fue con P2, ya que la respuesta sí estaba en los documentos, específicamente en TEORIAJUEGOS-12, pero el programa no puso ese fragmento entre los 3 que eligió para responder. Lo tuve que checar y llegué a que el problema era que la pregunta decía “prueba de cierre” y en el documento aparecía como “examen final”. Aunque se referían a lo mismo, estaban escritos de diferente manera y el programa no logró relacionarlos lo suficiente.

También tuve otro problema con P3. En este caso sí encontró el fragmento correcto, COMERCIO-03, y ahí estaba la información que necesitaba para contestar, pero el modelo dijo que no había suficiente evidencia. Con esto entendí que el programa puede fallar de dos formas diferentes: porque no encuentra la información correcta o porque sí la encuentra, pero no la usa de manera correcta al momento de responder.

Para intentar mejorar P2, probé cambiar K de 3 a 5. Esto lo hice para ver si, en lugar de darle al modelo los 3 fragmentos que más se parecían a la pregunta, le daba 5. Pensé que así podía aparecer el fragmento que tenía la respuesta, pero no funcionó y el resultado siguió igual, así que regresé K a 3.

Igual cambié las instrucciones que recibe el modelo porque al principio tuve un problema con N1. Le pregunté qué día era el examen final de Economía Pública y se inventó una fecha que no estaba en los documentos. Cambié las instrucciones para dejar más claro que no podía inventar o completar información que no apareciera en los textos. Después de hacer ese cambio, contestó EVIDENCIA INSUFICIENTE. Al final, las 3 preguntas que no tenían respuesta en los documentos fueron contestadas de esta manera, así que ese problema quedó corregido.

Como mejora, haría que el programa reconozca mejor cuando una pregunta dice lo mismo que el documento pero con palabras diferentes. Creo que eso ayudaría con preguntas como P2 sin tener que poner una regla especial solamente para esa pregunta.