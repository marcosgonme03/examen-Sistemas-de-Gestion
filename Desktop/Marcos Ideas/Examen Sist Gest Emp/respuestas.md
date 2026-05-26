# Respuestas del examen · Sistemas de Gestión Empresarial

**Alumno:** Marcos · **Proyecto:** NeuralOps (Mini-SaaS unificado) · **Curso:** 2.º trimestre 2026

Las cuatro competencias se demuestran sobre la **misma aplicación Flask** (`app.py`), accesible en `http://localhost:5050`. Cada parte vive en una ruta independiente (`/parte1` a `/parte4`) y puede grabarse por separado. A continuación se desarrolla cada pregunta con la estructura solicitada de 4-6 párrafos y, al final, se incluye un guión específico de qué mostrar de la app y qué fragmento de código durante la grabación del vídeo.

---

## 1 · Ollama + Modelos de IA

**Introducción.** La primera parte del proyecto demuestra la integración de un modelo de lenguaje local mediante Ollama dentro de un Mini-SaaS empresarial. Para esta competencia he construido la ruta `/parte1` de NeuralOps, donde el usuario puede chatear con cualquier modelo instalado, comparar dos modelos en paralelo y consultar un catálogo razonado con la justificación técnica de la elección. El objetivo es probar que la IA generativa no necesita servicios en la nube para funcionar: con un equipo de gama media (16 GB de RAM, sin GPU dedicada) se pueden ejecutar modelos de 3 a 8 mil millones de parámetros y obtener respuestas útiles en pocos segundos.

**Cómo se usa el programa (1/2).** En la pantalla de la Parte 1 hay dos paneles principales. En el de la izquierda, el usuario selecciona un modelo del desplegable (cada modelo lleva una etiqueta de "recomendado" cuando corresponde), pulsa el botón **Ejemplo** para cargar un prompt empresarial ya preparado (por ejemplo, redactar un email de reclamación de factura) y ejecuta la consulta con **Ejecutar**. El sistema envía el prompt al endpoint `/api/ollama/chat` y muestra la respuesta como un mensaje de chat, con metadatos reales debajo: el modelo usado, los milisegundos que ha tardado, una estimación de tokens por segundo y si la respuesta provino de Ollama o del motor de fallback.

**Cómo se usa el programa (2/2).** En el panel derecho está la herramienta de comparativa: se eligen dos modelos distintos en sendos desplegables, se escribe la misma pregunta y al pulsar **Comparar** la aplicación lanza la consulta a ambos modelos y devuelve dos tarjetas con las respuestas y sus tiempos respectivos. Debajo se renderiza una **tabla de catálogo** donde cada fila muestra el modelo, su familia (Meta, Mistral, Google, Microsoft, Alibaba…), parámetros, RAM aproximada y unas barras gráficas con sus puntuaciones internas de velocidad, calidad y soporte de español. Al final del panel se redacta la justificación del modelo elegido y los compromisos asumidos.

**Tecnologías (1/2).** El backend es Python 3 con Flask 3 sirviendo plantillas Jinja2 y endpoints JSON. La comunicación con Ollama se hace mediante `urllib.request` contra su API HTTP nativa en `localhost:11434`, sin librerías intermedias. La función central es `ollama_generate`, que envía un payload con el prompt y un bloque `options` cuidadosamente afinado: `num_predict` para acotar la longitud de salida (más respuesta corta = más rápida), `num_ctx` ajustado a 2 048 (suficiente para el caso de uso y mucho más rápido que el contexto por defecto), `top_k`, `top_p` y `repeat_penalty` para acelerar el sampling, y `keep_alive=10m` para que el modelo permanezca cargado en RAM entre peticiones sucesivas y la segunda consulta sea casi instantánea.

**Tecnologías (2/2).** El modelo elegido por defecto es **`llama3.2:3b`**, una elección razonada: Llama 3.2 con 3 000 millones de parámetros y cuantización Q4 consume aproximadamente 2 GB de RAM, responde en 2-4 segundos en CPU, y mantiene una calidad notable en español, que era un requisito imprescindible para una demo en vivo durante el examen. Como alternativa se podrían usar `llama3.1:8b` (mejor calidad pero 8-15 s por respuesta), `phi3:mini` o `gemma2:2b` (velocísimos pero peor español), `qwen2.5:7b` (excelente multilingüe pero más RAM) o `deepseek-r1:7b` (razonamiento muy verboso). El frontend muestra esta comparativa con barras visuales para que la decisión sea defendible. Adicionalmente, si el modelo configurado no estuviese instalado, `detect_best_model()` auto-detecta el mejor disponible al arrancar la app.

**Cierre.** El resultado es un módulo que demuestra de forma transparente que la IA local es viable para un sistema de gestión empresarial: el cliente no depende de una nube externa, los datos no salen de su máquina, y los tiempos de respuesta son suficientes para una experiencia interactiva. La arquitectura permite cambiar de modelo sin tocar el código y la comparativa lado a lado convierte la elección en una decisión técnica argumentada, no en un capricho.

---

## 2 · Entrenamiento de IA

**Introducción.** La segunda parte responde a la pregunta de cómo "entrenar" la IA con datos propios, demostrando un diferencial real entre la respuesta antes y después del proceso. He optado por la técnica **Retrieval-Augmented Generation (RAG)** con un índice **TF-IDF** construido desde cero, sin librerías externas. RAG es exactamente la misma técnica que utilizan Notion AI, Microsoft Copilot o ChatGPT cuando uno sube archivos: el modelo no se reentrena (eso requeriría una GPU de 24 GB y horas de cómputo), sino que se le inyecta el contexto relevante para que responda con el conocimiento del dominio del cliente.

**Cómo se usa el programa (1/2).** En la ruta `/parte2` aparecen dos paneles. En el de la izquierda, el usuario escribe una pregunta o pulsa uno de los cinco ejemplos prefabricados (por ejemplo, "¿Cuál es la política de devoluciones de NeuralOps?") y dispone de dos botones: **Preguntar SIN entrenar**, habilitado siempre, y **Preguntar CON entrenamiento**, que arranca deshabilitado y solo se activa cuando se ha entrenado el índice. Cada respuesta aparece como una tarjeta con borde de color: roja-cian para la fase "antes" y verde para "después", permitiendo apreciar visualmente la mejora.

**Cómo se usa el programa (2/2).** En el panel derecho está el control del entrenamiento: el dataset (data/dataset.json, con 14 pares pregunta/respuesta sobre la empresa ficticia NeuralOps) se muestra renderizado con sintaxis JSON destacada. Al pulsar **Entrenar (indexar dataset)** se llama a `/api/training/train`, que vectoriza todos los documentos en menos de 50 ms y muestra tres métricas: documentos indexados, tokens únicos y tiempo de indexación. A partir de ese momento, al hacer la misma pregunta en modo "después", la aplicación recupera los dos documentos más relevantes, los inyecta como contexto al modelo y muestra debajo de la respuesta un bloque "Contexto recuperado" con el score TF-IDF de cada documento usado.

**Tecnologías (1/2).** El núcleo es la clase `TFIDFIndex` en `app.py`, que implementa term frequency y inverse document frequency manualmente sobre `collections.Counter`, sin scikit-learn ni transformers. Tokeniza con una expresión regular que respeta tildes y caracteres ibéricos (`[a-záéíóúüñ0-9]+`). En cada consulta del usuario calcula el score como suma de `tf_query × tf_doc × idf` y devuelve los top-K documentos. Es una implementación honesta y reproducible, perfecta para defender en clase porque cada paso es inspeccionable.

**Tecnologías (2/2).** Sobre ese índice se construye el flujo RAG: al recibir una pregunta en fase "después", el endpoint `/api/training/ask` recupera el contexto, lo inserta en el system prompt como "información interna de la empresa" y se la envía a Ollama con un techo de 220 tokens de salida para que la respuesta sea rápida. El frontend renderiza con CSS dark y muestra tanto la respuesta como los metadatos del proceso. La justificación técnica defendible es clara: el fine-tuning completo o LoRA requerirían CUDA y bibliotecas pesadas (PEFT, bitsandbytes); embeddings densos como sentence-transformers darían mejor calidad pero añaden dependencias externas; TF-IDF demuestra el concepto exactamente igual con código transparente.

**Cierre.** El resultado tangible es que, sin entrenar, el modelo o bien se inventa la respuesta o admite que no la sabe; tras pulsar Entrenar, la misma pregunta devuelve la información exacta del dataset interno. El diferencial es evidente para el espectador del vídeo y demuestra que se entiende el concepto de adaptación a dominio sin necesidad de un proceso de fine-tuning real.

---

## 3 · MCP · Conexión IA ↔ Herramientas (Mini-SaaS)

**Introducción.** La tercera parte es el ejercicio clave del examen, marcado como el más importante. He desarrollado un Mini-SaaS donde el usuario formula preguntas en lenguaje humano y la IA las transforma en peticiones estructuradas a las herramientas internas del sistema, las ejecuta sobre la base de datos y reinterpreta el resultado en lenguaje natural. Es exactamente el flujo del **Model Context Protocol (MCP)**, el estándar abierto creado por Anthropic en 2024 que ya adoptan OpenAI, Google y Microsoft para conectar modelos de IA con aplicaciones reales.

**Cómo se usa el programa (1/2).** En `/parte3` el usuario escribe libremente en el cuadro de texto (por ejemplo, "Búscame los clientes que no han pagado" o "Dame las ventas del último mes") y pulsa **Ejecutar pipeline**. También dispone de ocho ejemplos rápidos a un clic. Tras la pulsación, en el panel central aparece la **bitácora del pipeline** dividida en tres pasos visibles secuencialmente: detección de intención, ejecución de la herramienta e interpretación en lenguaje natural. Cada paso muestra su contenido en JSON con sintaxis coloreada y el tiempo de ejecución en milisegundos.

**Cómo se usa el programa (2/2).** En el paso 1 se muestra qué herramienta se ha elegido, con qué argumentos y qué parser la decidió (reglas regex u Ollama). En el paso 2 se ven los datos crudos devueltos por la base de datos: nombres de clientes, importes, fechas. En el paso 3 se muestra la metadata del proceso. Finalmente, debajo del pipeline, una tarjeta destacada con efecto typewriter va escribiendo letra a letra la **respuesta final** en lenguaje humano, exactamente como respondería un asistente experto. En el panel izquierdo se listan las 7 herramientas registradas, lo que permite al evaluador entender el alcance.

**Tecnologías (1/2).** El registro de herramientas es un diccionario Python `TOOLS` donde cada entrada vincula un nombre con una función Python y un esquema de parámetros: `buscar_clientes`, `consultar_facturas`, `obtener_ventas`, `reservar_cita`, `generar_presupuesto`, `analizar_tickets` y `top_clientes`. Cada función ejecuta SQL sobre SQLite y devuelve estructuras JSON. La detección de intención se hace en dos capas para que sea siempre rápida y robusta: primero un conjunto de reglas regex sobre el texto (instantáneo y determinista) y, solo si ninguna matchea, una llamada a Ollama con un system prompt específico de parser JSON estructurado, con `temperature=0` y `max_tokens=120` para que responda en menos de un segundo.

**Tecnologías (2/2).** La interpretación natural del resultado se hace con `ollama_generate` aplicando un system prompt que pide un resumen de 2-3 frases con datos concretos y un cap de 180 tokens para que la respuesta llegue en pocos segundos. Todo el front-end está construido con HTML + Jinja2 + JavaScript vanilla, sin frameworks: el efecto typewriter se hace con una función asíncrona que va anexando caracteres con `setTimeout`. El diseño es responsive, dark, con bordes laterales coloreados por paso para reforzar la idea de pipeline.

**Cierre.** El resultado es que una persona sin conocimientos técnicos puede preguntar "¿quiénes me deben dinero?" y obtener directamente la respuesta, mientras que el evaluador ve con total transparencia cómo la IA ha mapeado la intención a una llamada a función, ha ejecutado SQL real sobre la base de datos y ha redactado la respuesta humana. Es el patrón que diferencia un chatbot estático de un copiloto integrado en un ERP.

---

## 4 · IA Agéntica · Agente autónomo

**Introducción.** La cuarta parte demuestra una IA no conversacional e independiente: en lugar de responder a turnos, recibe una misión y trabaja sola hasta cumplirla, generando planes, ejecutando herramientas, evaluando los resultados intermedios y entregando un informe ejecutivo final. La ruta `/parte4` implementa este agente, que se apoya en exactamente las mismas herramientas MCP de la Parte 3 pero las invoca de forma autónoma según un plan que él mismo elabora.

**Cómo se usa el programa (1/2).** El usuario escribe una misión en lenguaje natural (por ejemplo, "Analiza la cartera de clientes y dime quiénes tienen mayor riesgo de impago") o pulsa una de las cuatro misiones de ejemplo disponibles, y luego **Lanzar agente**. Inmediatamente la bitácora del agente comienza a poblarse en tiempo real con eventos de distintos tipos, cada uno con su propio color y borde lateral: **misión** (qué se ha pedido), **plan** (lista numerada de pasos), **pensamiento** (qué va a hacer en cada paso), **acción** (qué tool ha invocado), **observación** (qué ha aprendido al analizar los datos), **error** (si algo falla y reintenta), **resultado** (el informe final) y **fin**.

**Cómo se usa el programa (2/2).** En el caso concreto de la misión de impago, el agente genera un plan de cuatro pasos: identifica clientes morosos, recupera todas las facturas vencidas, cruza los datos calculando una puntuación de riesgo (alto/medio/bajo según deuda) y, finalmente, redacta un informe ejecutivo. La bitácora muestra incluso una tabla con el ranking de clientes ordenado por deuda acumulada, lo que da credibilidad visual al análisis. Para otras misiones (ventas, tickets, auditoría general) el plan se adapta dinámicamente, demostrando que no es un guión rígido sino un planner real.

**Tecnologías (1/2).** El núcleo es la función `_agent_plan` que, a partir de palabras clave en la misión (riesgo/impago/moroso, ventas/informe, tickets/soporte), genera la secuencia de pasos. El loop principal en `/api/agent/run` itera sobre el plan: para cada paso decide si invocar una herramienta MCP del catálogo o una herramienta interna del agente (`__analyze_risk__`, `__analyze_sales__`, `__prioritize__`, `__generate_report__`). Mantiene una **memoria de trabajo** (un diccionario Python) que persiste entre pasos, de modo que el análisis de riesgo puede usar los datos cargados en el paso anterior. Si una tool falla, captura la excepción y reintenta con argumentos por defecto, lo que se considera una capacidad básica pero auténtica de auto-recuperación.

**Tecnologías (2/2).** La fase final, la redacción del informe, se hace con Ollama recibiendo como contexto toda la memoria del agente serializada en JSON, con un system prompt que pide un informe ejecutivo de 120-180 palabras estructurado en situación / hallazgos / recomendaciones, con un techo de 320 tokens para que llegue rápido. El frontend renderiza los eventos con un pequeño delay entre cada uno (de 200 a 900 ms según el tipo) para dar la sensación de que el agente está "pensando" en vivo, lo cual mejora la experiencia narrativa en el vídeo.

**Cierre.** El resultado es una demostración clara de la diferencia entre chatbot y agente: iniciativa (el agente decide qué hacer), memoria (acumula contexto entre pasos), planificación (descompone la misión), reintentos (resiste fallos) e informe estructurado (entrega un producto, no un mensaje). Es una arquitectura agéntica completa, simplificada pero funcional, perfectamente defendible como prueba de concepto de IA autónoma aplicada a la gestión empresarial.

---

# Guión específico para los vídeos (qué app + qué código mostrar)

> Cada vídeo dura entre 1 y 3 minutos. Para cada uno se muestra **primero la aplicación funcionando** y, en la última franja del vídeo, **el fragmento de código** responsable de esa parte. La app tiene la ruta `/codigo` que renderiza el código fuente con resaltado dentro del propio navegador, lo cual evita tener que abrir el editor durante la grabación. Se accede desde la barra lateral → "Código fuente".

## Vídeo 1 · Ollama + Modelos (≈ 2:00)

**Parte de la app (≈ 0:00 – 1:20):**
1. Abrir `http://localhost:5050/parte1`. Comentar el banner de estado lateral: "Ollama conectado, X modelos disponibles".
2. Mostrar el desplegable de modelos y elegir el recomendado (`llama3.2:3b`).
3. Pulsar **Ejemplo** para cargar un prompt empresarial, luego **Ejecutar**.
4. Leer la respuesta y, sobre todo, los metadatos: "1 800 ms, 12 tokens/s, fuente: ollama".
5. Cambiar a un modelo más pequeño (`gemma2:2b` o `phi3:mini`), volver a ejecutar y comentar la diferencia de velocidad y calidad.
6. Ir al panel derecho de comparativa: elegir dos modelos distintos, lanzar la misma pregunta y mostrar las dos tarjetas con los tiempos.
7. Hacer scroll a la **tabla del catálogo** y enseñar las barras de velocidad/calidad/español + el párrafo de justificación de Llama 3 8B y los trade-offs.

**Parte de código (≈ 1:20 – 2:00):**
- Navegar a `/codigo?f=app.py` desde la barra lateral.
- Buscar y mostrar en pantalla **la función `ollama_generate`** (líneas ~276-317). Explicar en voz alta: payload con `model`/`prompt`, bloque `options` con `num_predict` (cap de longitud para respuestas rápidas), `num_ctx=2048`, `keep_alive=10m` para mantener el modelo caliente, y los parámetros de sampling `top_k`/`top_p`.
- Bajar al diccionario **`MODEL_CATALOG`** (líneas ~337-411): mostrar cómo cada modelo tiene puntuaciones de velocidad, calidad, RAM y español que alimentan la tabla del frontend.
- Cerrar diciendo: "Esta justificación técnica es la que da soporte a la elección del modelo".

## Vídeo 2 · Entrenamiento (≈ 2:30)

**Parte de la app (≈ 0:00 – 1:40):**
1. Abrir `http://localhost:5050/parte2`. El badge lateral indica "Índice RAG no entrenado".
2. Mostrar el dataset JSON en el panel derecho (14 pares pregunta/respuesta sobre la empresa ficticia).
3. Escribir "¿Qué incluye el plan Premium?" y pulsar **Preguntar SIN entrenar**. Comentar que la respuesta es genérica o admite desconocimiento.
4. Pulsar **Entrenar**. Mostrar las métricas: "14 documentos, ~95 tokens únicos, < 50 ms". El badge lateral pasa a "Índice RAG: 14 docs".
5. Misma pregunta, pulsar **Preguntar CON entrenamiento**. Mostrar la respuesta correcta y el bloque "Contexto recuperado" con el score TF-IDF y el documento original.
6. (Opcional) repetir con otra pregunta como "¿Cómo se calcula el descuento por volumen?" para reforzar.

**Parte de código (≈ 1:40 – 2:30):**
- Ir a `/codigo?f=app.py` y mostrar la **clase `TFIDFIndex`** (líneas ~420-466). Explicar `fit` (cómo construye `df` y `tf` por documento) y `query` (cómo calcula el score sumando `tf_query × tf_doc × idf`).
- Mostrar la función `_tokenize` justo encima (regex con tildes españolas).
- Saltar al endpoint **`api_training_ask`** (líneas ~835-893). Explicar el branching: en "antes" se llama al modelo sin contexto, en "después" se recuperan los top-K documentos del índice y se inyectan como system prompt. Resaltar el `max_tokens=220`.
- Cerrar: "Esto es RAG, exactamente lo que hace Notion AI o Copilot cuando subes archivos".

## Vídeo 3 · MCP — Tool Calling (≈ 2:30 · EL MÁS IMPORTANTE)

**Parte de la app (≈ 0:00 – 1:40):**
1. Abrir `http://localhost:5050/parte3`. Mostrar el panel izquierdo con las 7 herramientas registradas y leer 2-3 nombres.
2. Pulsar el ejemplo **"Búscame los clientes que no han pagado"**.
3. Comentar uno a uno los tres pasos que van apareciendo:
   - **Paso 1 — Detección de intención:** mostrar el JSON con `tool: "consultar_facturas"`, `args: {"estado":"vencida"}`, `parser: "rule-based-parser"`.
   - **Paso 2 — Ejecución:** la tabla de facturas vencidas reales devueltas por SQLite.
   - **Paso 3 — Interpretación:** los milisegundos.
4. Resaltar con énfasis la **tarjeta destacada de abajo** donde la respuesta final va apareciendo con efecto typewriter.
5. Probar un segundo ejemplo como "Dame las ventas del último mes" para mostrar que el pipeline se adapta a otra tool diferente.
6. Cerrar con "Esto es MCP, el estándar abierto creado por Anthropic en 2024 y adoptado por OpenAI, Google y Microsoft".

**Parte de código (≈ 1:40 – 2:30):**
- Ir a `/codigo?f=app.py`. Mostrar el diccionario **`TOOLS`** (líneas ~605-642): cada entrada es nombre → función Python + descripción + esquema de argumentos. Explicar que esto es exactamente el "manifiesto de herramientas" que define MCP.
- Mostrar `INTENT_RULES` (líneas ~649-679): la lista de patrones regex que mapean frases a tools.
- Mostrar la función **`parse_intent`** (líneas ~682-721): explicar la estrategia híbrida de doble parser — reglas primero (instantáneo) y Ollama como fallback solo si no hay match.
- Finalmente, el endpoint **`api_mcp_run`** (líneas ~900-960): el pipeline de tres pasos (detectar intención → ejecutar tool → interpretar). Resaltar el cap de `max_tokens=180` en la interpretación final, que es lo que mantiene la respuesta rápida.

## Vídeo 4 · Agente autónomo (≈ 2:45)

**Parte de la app (≈ 0:00 – 1:50):**
1. Abrir `http://localhost:5050/parte4`. Feed vacío con mensaje "El agente esperando misión…".
2. Pulsar la misión de ejemplo **"Analiza la cartera de clientes y dime quiénes tienen mayor riesgo de impago"** y pulsar **Lanzar agente**.
3. A medida que aparecen los eventos en directo, ir comentándolos uno a uno:
   - **PLAN** (color violeta): "Ha generado un plan de 4 pasos".
   - **PENSAMIENTO + ACCIÓN** alternándose: el agente decide y ejecuta.
   - **OBSERVACIÓN** (color naranja): aparece la tabla con clientes ordenados por deuda y nivel de riesgo ALTO/MEDIO/BAJO.
   - **RESULTADO**: el informe ejecutivo redactado por la IA. Leer las primeras 2-3 frases en voz alta.
4. Si queda tiempo, lanzar una segunda misión diferente ("Revisa los tickets de soporte y propón plan de acción") para demostrar que el plan se adapta a la misión.
5. Bajar a la **tabla "Chatbot vs Agente"** del final y leer rápidamente las diferencias clave: iniciativa, memoria, planificación, reintentos, informe estructurado.

**Parte de código (≈ 1:50 – 2:45):**
- Ir a `/codigo?f=app.py`. Mostrar la función **`_agent_plan`** (líneas ~961-991): cómo decide la secuencia de pasos según palabras clave en la misión (riesgo, ventas, tickets, genérico).
- Mostrar el loop principal en **`api_agent_run`** (líneas ~993-1175): destacar la variable `memoria = {}` que persiste entre pasos, los bloques `if tool == "__analyze_risk__"` con su lógica de cruce de datos, el bloque `if tool == "__generate_report__"` con la llamada a Ollama capada a 320 tokens, y el bloque `except Exception as e:` con el reintento automático.
- Cerrar diciendo: "Iniciativa + memoria + planificación + reintentos + informe estructurado: eso es una IA agéntica, no un chatbot".

---

## Notas finales para la grabación

- **Antes de empezar:** lanzar `python app.py`, abrir `http://localhost:5050` y comprobar que el badge lateral marca "Ollama conectado". Si no, todavía funciona con el motor de fallback y se puede grabar igualmente; en ese caso, mencionarlo brevemente en el vídeo.
- **Tiempos de respuesta esperados** con las optimizaciones aplicadas (modelo `llama3.2:3b`, `num_ctx=2048`, `keep_alive=10m`, `num_predict` acotado): chat de la Parte 1 entre 1-3 s, fase "después" de la Parte 2 entre 2-4 s, pipeline completo de la Parte 3 entre 3-5 s (la mayor parte gastada en el paso 3 de redacción), agente de la Parte 4 entre 8-15 s para un plan de 4 pasos.
- **Plan B si Ollama se cae durante la grabación:** seguir igual. El parser regex de intenciones es instantáneo y la app está diseñada para que cada pantalla siga funcionando con el motor de fallback. En la narración basta con decir "el pipeline es el mismo, simplemente la última frase se construye con plantillas en vez de con el modelo".
