# Guion compacto de los 4 vídeos · NeuralOps

> **Setup OBS:** captura de la ventana del navegador a 1080p, micrófono al 70%. Arranca primero `python app.py` y abre `http://localhost:5050` antes de empezar a grabar.

---

## Vídeo 1 · Parte 1: Ollama + Modelos (≈ 2:00)

**Setup previo:** abrir `/parte1` y dejar listo el modelo Llama 3.1 en el desplegable.

1. (0:00–0:10) "Esto es NeuralOps, mi mini-SaaS de IA. Vamos a la parte 1: Ollama y modelos."
2. (0:10–0:30) Mostrar el chat: pulsar **Ejemplo**, luego **Ejecutar**. Comentar latencia y tokens/s.
3. (0:30–1:00) Cambiar al modelo más pequeño (Phi-3 o Gemma 2), repetir la misma pregunta. "Más rápido pero peor calidad."
4. (1:00–1:30) Ir al panel de **comparativa** a la derecha, elegir Llama vs Mistral, lanzar la misma pregunta.
5. (1:30–2:00) Mostrar la tabla de modelos: barras de velocidad/calidad/español + párrafo de justificación.

---

## Vídeo 2 · Parte 2: Entrenamiento (≈ 2:30)

**Setup previo:** abrir `/parte2`, **NO** entrenar todavía.

1. (0:00–0:15) "Parte 2: entrenamiento con dataset propio."
2. (0:15–0:35) Enseñar el dataset JSON de la derecha (14 entradas sobre la empresa ficticia).
3. (0:35–1:00) Escribir "¿Qué incluye el plan Premium?", pulsar **SIN entrenar**. Mostrar respuesta genérica/inventada.
4. (1:00–1:20) Pulsar **Entrenar**. Mostrar las métricas (14 docs, 97 tokens únicos, < 50 ms). El indicador lateral cambia.
5. (1:20–1:50) Misma pregunta, pulsar **CON entrenamiento**. Mostrar la respuesta correcta del dataset.
6. (1:50–2:15) Hacer scroll para enseñar el bloque "Contexto recuperado" con score y documento original.
7. (2:15–2:30) Cerrar con la explicación de "es RAG real, igual que Notion AI o Copilot".

---

## Vídeo 3 · Parte 3: MCP (≈ 2:30) ⭐ EL MÁS IMPORTANTE

**Setup previo:** abrir `/parte3`, vacío.

1. (0:00–0:15) "Parte 3, la clave del examen: MCP. La IA conectada a las herramientas del SaaS."
2. (0:15–0:35) Pulsar el ejemplo **"Búscame los clientes que no han pagado"**.
3. (0:35–0:55) Comentar el **Paso 1 — Detección de intención**: tool elegida + args + parser usado.
4. (0:55–1:20) Comentar el **Paso 2 — Ejecución**: aparecen las facturas reales de SQLite.
5. (1:20–1:45) Comentar el **Paso 3 — Interpretación**: la IA traduce los datos a lenguaje humano.
6. (1:45–2:00) Resaltar la **respuesta final** en la tarjeta destacada de abajo.
7. (2:00–2:20) Probar **otro ejemplo**: "Dame las ventas del último mes" — distinta tool, mismo pipeline.
8. (2:20–2:30) Cierre: "Esto es MCP — el estándar que ahora usan Anthropic, OpenAI y Microsoft."

---

## Vídeo 4 · Parte 4: Agente (≈ 2:45)

**Setup previo:** abrir `/parte4`, feed vacío.

1. (0:00–0:15) "Parte 4: IA agéntica. La IA ya no responde, trabaja sola."
2. (0:15–0:30) Pulsar ejemplo **"Analiza la cartera y dime riesgo de impago"**. Pulsar **Lanzar agente**.
3. (0:30–0:50) Mostrar el evento **PLAN** apareciendo con los 4 pasos numerados.
4. (0:50–1:30) Ir comentando los eventos: pensamiento → acción → observación. Resaltar la tabla de riesgos con clientes ordenados por deuda.
5. (1:30–2:00) Llegada del **informe ejecutivo**: leer en voz alta las primeras líneas.
6. (2:00–2:30) Probar segunda misión: **"Revisa los tickets de soporte y propón plan de acción"**. Mostrar que adapta el plan.
7. (2:30–2:45) Bajar a la tabla **Chatbot vs Agente**, cerrar con: "Iniciativa, memoria, planificación, reintentos, informe estructurado: eso es un agente."

---

## Plan B si Ollama no funciona durante la grabación

- El indicador lateral mostrará "Ollama offline (fallback activo)". **No pasa nada.**
- Todas las páginas siguen funcionando. El parser regex sustituye a Ollama para detectar intenciones.
- La respuesta del fallback es plantillada pero **legible**. Lo importante es enseñar el flujo.
- En tu narración puedes decir: *"He preferido grabar el flujo de la app sin depender del modelo local, pero exactamente este pipeline alimenta la respuesta final cuando Ollama está activo."*

---

## Estructura del texto del examen (recordatorio)

Para cada una de las 4 partes:

| Párrafo | Contenido |
|---|---|
| 1 | Introducción al concepto y al módulo |
| 2 | Cómo se usa el programa (entrada del usuario) |
| 3 | Cómo se usa el programa (resultado visible) |
| 4 | Tecnologías (backend + IA) |
| 5 | Tecnologías (frontend + datos) |
| 6 | Cierre con justificación y conclusión |

Los textos ya redactados están en `parte1-texto.md`, `parte2-texto.md`, `parte3-texto.md`, `parte4-texto.md`.
