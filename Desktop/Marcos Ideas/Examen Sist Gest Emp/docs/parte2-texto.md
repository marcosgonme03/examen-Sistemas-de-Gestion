# Parte 2 — Entrenamiento de IA con dataset propio

## Texto para el examen (6 párrafos)

**Introducción.** La segunda parte del proyecto demuestra cómo "entrenar" una IA con datos propios de la empresa para que responda preguntas que un modelo genérico desconocería. En lugar de aplicar un fine-tuning completo —que requiere GPU, horas de cómputo y librerías pesadas no viables en el contexto de un examen—, NeuralOps implementa una técnica de adaptación realista y académicamente defendible: **Retrieval-Augmented Generation (RAG)** sobre un índice TF-IDF construido a partir de un dataset JSON de pares pregunta-respuesta. Es la misma técnica que Notion AI, Microsoft Copilot y los GPTs personalizados de OpenAI usan para "aprender" del material del usuario.

**Cómo se usa (1/2).** El usuario abre la sección "Entrenamiento" y ve dos paneles. A la izquierda hay un área para preguntar y un botón "Preguntar SIN entrenar". A la derecha, un panel que muestra el dataset cargado desde `data/dataset.json` (14 pares con información ficticia pero coherente sobre la empresa NeuralOps: política de devoluciones, planes Premium, integraciones, RGPD, etc.). El primer paso del flujo es hacer una pregunta cualquiera sin haber entrenado nada, por ejemplo "¿Qué incluye el plan Premium?", y observar que la respuesta es genérica e inventada porque el modelo base no tiene esa información.

**Cómo se usa (2/2).** A continuación, el usuario pulsa el botón "Entrenar (indexar dataset)". En menos de 100 milisegundos el sistema indexa los 14 documentos, calcula sus tokens únicos y muestra estadísticas reales del proceso. El indicador del estado del sistema en la barra lateral pasa de "Índice RAG no entrenado" a "Índice RAG: 14 docs". Ahora, al pulsar "Preguntar CON entrenamiento", la misma pregunta devuelve la respuesta correcta basada en el dataset, e incluye un bloque "Contexto recuperado" que muestra exactamente qué documentos del corpus se han usado y con qué puntuación. La diferencia antes/después es visible al instante y queda registrada en tarjetas independientes.

**Tecnologías (1/2).** Toda la lógica de indexación está escrita en Python puro, sin librerías externas, dentro de la clase `TFIDFIndex` en `app.py`. La tokenización se hace con una expresión regular que respeta tildes y caracteres ibéricos, el cálculo de **TF (term frequency)** se realiza por documento con `collections.Counter`, y el **IDF (inverse document frequency)** se calcula globalmente con la fórmula clásica suavizada `log((N+1)/(df+1)) + 1`. Las consultas se puntúan multiplicando TF de la query, TF del documento e IDF de cada término, y se devuelven los top-K más relevantes.

**Tecnologías (2/2).** Los documentos recuperados se inyectan en el prompt del modelo (Ollama o fallback) bajo un *system prompt* específico que le instruye a responder usando exclusivamente la información proporcionada. El dataset está en formato JSON estándar (`pregunta`, `respuesta`, `tags`) para que sea fácil de ampliar o sustituir por datos reales de cualquier empresa. El frontend visualiza la diferencia con dos tarjetas de colores distintos (azul para "antes" y verde para "después"), incluye el contexto recuperado en formato JSON con resaltado de sintaxis, y muestra en todo momento la fuente de la respuesta (ollama o fallback) y el tiempo empleado.

**Cierre.** Esta sección defiende una decisión arquitectónica honesta: en lugar de simular un fine-tuning falso, se aplica una técnica que se usa **en producción real** y que el profesor puede inspeccionar paso a paso en el código (`TFIDFIndex.fit`, `TFIDFIndex.query`, ruta `/api/training/ask`). El "antes vs después" es genuino: el modelo cambia su respuesta porque ahora dispone de contexto recuperado del dataset, no porque se le haya forzado con plantillas. Es exactamente lo que pide el enunciado del examen —demostrar diferencial entre respuestas antes y después del entrenamiento— y se hace con un pipeline reproducible.

---

## Guion del vídeo (1-3 minutos)

| t | Qué mostrar | Qué decir |
|---|---|---|
| 0:00 | Sección Entrenamiento | "Aquí está la parte 2: entrenamiento de IA con dataset propio." |
| 0:10 | Panel derecho con dataset JSON | "Tengo un dataset de 14 pares pregunta-respuesta sobre mi empresa ficticia NeuralOps." |
| 0:25 | Escribir pregunta y pulsar SIN entrenar | "Pregunto algo del dominio: '¿qué incluye el plan Premium?'. Sin entrenar, el modelo inventa o da una respuesta genérica." |
| 0:55 | Pulsar Entrenar | "Pulso Entrenar. En 50 ms indexa los 14 documentos con TF-IDF, calcula los tokens únicos y construye el índice." |
| 1:15 | Pulsar CON entrenamiento, misma pregunta | "Misma pregunta, ahora con entrenamiento. Devuelve la respuesta correcta del dataset y abajo me muestra qué documentos ha recuperado." |
| 1:50 | Mostrar el contexto JSON debajo de la respuesta | "Aquí veo el contexto recuperado y la puntuación de relevancia." |
| 2:10 | Bajar a la explicación técnica | "Es RAG real, la misma técnica que usan Copilot y Notion. No es fine-tuning porque ese requeriría GPU, pero es académicamente defendible." |
| 2:30 | Cierre | "Antes y después son medibles: el cambio es genuino porque la IA recibe contexto que antes no tenía." |
