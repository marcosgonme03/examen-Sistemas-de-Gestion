# Parte 1 — Ollama + Modelos de IA

## Texto para el examen (6 párrafos)

**Introducción.** NeuralOps integra una capa de inteligencia artificial local mediante Ollama, un runtime ligero que permite ejecutar grandes modelos de lenguaje directamente en la máquina del usuario sin depender de servicios en la nube. La sección "Ollama + Modelos" del proyecto demuestra esta capacidad con una interfaz moderna desde la que se pueden lanzar prompts contra distintos modelos, comparar dos modelos en paralelo sobre la misma pregunta, y consultar una tabla técnica que justifica la elección final. El objetivo no es solo "que la IA responda", sino entender por qué se elige un modelo concreto frente a sus alternativas.

**Cómo se usa (1/2).** El usuario accede desde el menú lateral a la sección "Ollama + Modelos" y se encuentra con dos paneles: a la izquierda un chat con un selector de modelo, y a la derecha una herramienta de comparativa lado a lado. En el panel de chat introduce un prompt (por ejemplo "explica qué es un CRM en tres frases") y al pulsar "Ejecutar" la aplicación envía la petición al endpoint local de Ollama, recibe la respuesta y la muestra junto con métricas reales: el modelo usado, el tiempo en milisegundos y los tokens por segundo aproximados. Si Ollama no está corriendo, el sistema lo detecta automáticamente y activa un motor de fallback para que la demo nunca se rompa.

**Cómo se usa (2/2).** En el panel de comparativa, el usuario elige dos modelos distintos del desplegable y escribe una pregunta única. La aplicación lanza la misma consulta a ambos en paralelo y muestra las dos respuestas en tarjetas separadas con su latencia respectiva, lo que permite contrastar visualmente diferencias de calidad, velocidad y estilo entre, por ejemplo, Llama 3.1 8B y Phi-3 Mini. Debajo, una tabla con seis modelos del catálogo (Llama 3.1, Mistral, Phi-3, Gemma 2, Qwen 2.5, DeepSeek R1) ofrece barras visuales de velocidad, calidad y soporte de español, junto con un párrafo de justificación técnica que explica por qué se ha elegido Llama 3.1 8B con cuantización Q4_0 como modelo por defecto.

**Tecnologías (1/2).** El backend está construido en Python 3 con Flask, que expone dos endpoints REST: `/api/ollama/chat` para una petición simple y `/api/ollama/compare` para lanzar la misma pregunta contra varios modelos. La comunicación con Ollama se realiza por HTTP directo a `http://localhost:11434/api/generate`, sin librerías intermedias, lo que mantiene el proyecto extremadamente ligero. El modelo recomendado es **llama3.1:8b-instruct-q4_0**, escogido por su equilibrio entre calidad (8.000 millones de parámetros), consumo (≈ 6 GB de RAM gracias a la cuantización Q4_0) y velocidad aceptable en CPU sin GPU dedicada.

**Tecnologías (2/2).** El frontend usa HTML, CSS personalizado con variables y diseño *glassmorphism* en modo oscuro, y JavaScript vanilla sin frameworks, para que no haya pasos de compilación ni dependencias npm. Las métricas de rendimiento (ms, tokens/s) se calculan en el propio backend a partir del tiempo real de respuesta y el número de tokens devueltos. La justificación técnica del modelo elegido se sostiene sobre cuatro criterios objetivos —velocidad, calidad, RAM y calidad en español— que se visualizan como barras puntuadas para que el espectador del vídeo capte la decisión de un vistazo, sin tener que leer documentación.

**Cierre.** Esta parte demuestra no solo que se sabe arrancar un modelo local, sino que se entienden los **trade-offs reales**: un Phi-3 de 3.800 millones de parámetros es 3 veces más rápido pero alucina más; Qwen 2.5 7B responde mejor en español pero consume más RAM; DeepSeek R1 razona mejor pero es verboso. Llama 3.1 8B Q4_0 es el equilibrio óptimo para una máquina de estudiante. La sección ofrece todo lo necesario para que el profesor pueda validar tanto la ejecución real del modelo como el criterio técnico detrás de la elección.

---

## Guion del vídeo (1-3 minutos)

| t | Qué mostrar | Qué decir |
|---|---|---|
| 0:00 | Página de inicio, sidebar visible | "Esta es NeuralOps, mi mini-SaaS. Voy a la parte 1, Ollama y modelos IA." |
| 0:10 | Sección Ollama abierta | "A la izquierda tengo el chat con el modelo, a la derecha la comparativa." |
| 0:18 | Pulsar "Ejemplo" y "Ejecutar" | "Lanzo un prompt y veo que el modelo Llama 3.1 8B responde en X milisegundos, con tantos tokens por segundo." |
| 0:50 | Cambiar modelo a Phi-3 y volver a lanzar | "Si cambio a un modelo más pequeño, Phi-3, veo que responde más rápido pero la calidad baja." |
| 1:15 | Ir al panel de comparativa | "Aquí puedo lanzar la misma pregunta a dos modelos a la vez." |
| 1:40 | Mostrar tabla de modelos | "Y aquí justifico por qué he elegido Llama 3.1 8B Q4_0: barras de velocidad, calidad y soporte en español." |
| 2:00 | Mostrar párrafo de justificación | "Es el equilibrio entre RAM razonable (6 GB), buena calidad y español aceptable." |
| 2:20 | Cierre | "Y si Ollama no está corriendo, el sistema lo detecta y activa el fallback." |
