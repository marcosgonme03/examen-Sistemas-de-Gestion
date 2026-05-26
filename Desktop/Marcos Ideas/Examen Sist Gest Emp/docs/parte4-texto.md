# Parte 4 — IA Agéntica (agente autónomo)

## Texto para el examen (6 párrafos)

**Introducción.** La cuarta parte demuestra el siguiente nivel de la inteligencia artificial aplicada: un **agente autónomo no conversacional**. A diferencia de un chatbot, que responde a un turno y se queda esperando, un agente recibe una misión y trabaja de forma independiente hasta completarla, planificando los pasos, ejecutando herramientas, evaluando los resultados intermedios, reintentando si falla y entregando finalmente un informe estructurado. NeuralOps implementa este patrón con un agente que reutiliza las mismas siete tools del módulo MCP pero las orquesta dentro de un bucle de razonamiento con memoria persistente entre pasos.

**Cómo se usa (1/2).** El usuario abre la sección "IA Agéntica" y se encuentra con dos paneles. A la izquierda introduce la misión —por ejemplo, "Analiza la cartera de clientes y dime quiénes tienen mayor riesgo de impago"— y pulsa "Lanzar agente". A la derecha aparece la "Bitácora del agente", un feed en tiempo real donde se van añadiendo eventos con colores distintos según su tipo: morado para la misión, azul para el plan, gris para los pensamientos del agente, verde para las acciones ejecutadas, naranja para las observaciones tras analizar datos, violeta para el resultado final y rojo para errores y reintentos.

**Cómo se usa (2/2).** El agente empieza generando un **plan de N pasos** que aparece como una lista numerada en pantalla. Luego va recorriendo cada paso: primero verbaliza su pensamiento ("paso 2: necesito obtener todas las facturas vencidas, voy a invocar `consultar_facturas`"), después ejecuta la tool y muestra una vista previa de los datos recibidos, y al llegar a los pasos de análisis cruza la información en su memoria interna (por ejemplo, asocia cada cliente moroso con la suma de sus facturas vencidas y le asigna una puntuación de riesgo ALTO, MEDIO o BAJO). El paso final es la **generación del informe ejecutivo**, donde el modelo redacta una conclusión profesional de 200-300 palabras con situación, hallazgos clave y recomendaciones.

**Tecnologías (1/2).** El núcleo del agente está en la función `api_agent_run` de `app.py`. El planificador (`_agent_plan`) examina la misión recibida y selecciona una plantilla de plan adecuada (cartera de riesgo, análisis de ventas, gestión de tickets o auditoría general). La memoria es un diccionario Python que persiste entre pasos: cada herramienta guarda su resultado bajo su propio nombre, lo que permite a los pasos posteriores cruzar datos. Hay además **tools sintéticas internas** prefijadas con guiones bajos (`__analyze_risk__`, `__analyze_sales__`, `__prioritize__`, `__generate_report__`) que no consultan la BD sino que procesan los datos ya cargados en memoria, demostrando capacidad de razonamiento estructurado y no solo de consulta.

**Tecnologías (2/2).** El bucle de ejecución incluye gestión de errores: si una tool lanza una excepción, el agente registra el evento como "error", informa de un reintento y vuelve a invocar la herramienta con argumentos por defecto. El informe ejecutivo final se genera concatenando toda la memoria del agente como contexto JSON y pidiendo al modelo (Ollama o fallback) que redacte un texto estructurado siguiendo un *system prompt* específico para analistas senior. El frontend transmite el resultado como un único JSON con todos los eventos y los pinta secuencialmente con animaciones de aparición, tablas para los datos tabulares y bloques de código con resaltado para los JSON, lo que da una sensación cinematográfica de "agente trabajando".

**Cierre.** Esta sección cumple los criterios definitorios de un agente: recibe una misión, planifica, ejecuta herramientas, mantiene memoria entre pasos, evalúa resultados intermedios, gestiona errores y entrega una salida estructurada. No es un chat con respuestas largas, sino un sistema autónomo que trabaja durante varios segundos —encadenando 4 a 7 acciones según la misión— sin intervención del usuario. La reutilización de las tools MCP de la Parte 3 demuestra además **coherencia arquitectónica**: las mismas herramientas que la IA usa de forma reactiva en MCP, el agente las orquesta de forma proactiva. Es una demostración honesta y bien empaquetada del concepto de IA agéntica aplicada a un sistema de gestión empresarial.

---

## Guion del vídeo (1-3 minutos)

| t | Qué mostrar | Qué decir |
|---|---|---|
| 0:00 | Sección Agente abierta | "Cuarta parte: IA agéntica. Aquí la IA no es un chat: trabaja sola." |
| 0:10 | Pulsar ejemplo de "Analiza cartera de clientes y riesgo de impago" | "Le doy una misión: analizar la cartera y detectar riesgo de impago." |
| 0:25 | Mostrar el evento "Plan" con los 4 pasos | "El agente lo primero que hace es generar un plan de 4 pasos." |
| 0:40 | Ver eventos de pensamiento + acción | "Va verbalizando sus pensamientos y luego ejecuta cada herramienta." |
| 1:00 | Ver evento de observación con tabla de riesgos | "Aquí ha cruzado datos: tres clientes morosos, dos con riesgo ALTO según la deuda total." |
| 1:25 | Llegar al informe ejecutivo final | "Y al final me redacta un informe ejecutivo completo: situación, hallazgos, recomendaciones." |
| 1:50 | Probar misión de tickets | "Pruebo otra misión: revisar tickets de soporte." |
| 2:15 | Mostrar nuevo plan adaptado | "Genera un plan distinto y los prioriza por urgencia." |
| 2:40 | Bajar a la tabla "Chatbot vs Agente" | "Aquí la diferencia clave: iniciativa, memoria, planificación, reintentos, informe estructurado." |
| 2:55 | Cierre | "Es IA agéntica real, no marketing." |
