# Parte 3 — MCP · Conexión de IA a herramientas (el ejercicio clave)

## Texto para el examen (6 párrafos)

**Introducción.** La tercera parte del proyecto materializa el concepto **MCP (Model Context Protocol)**, el estándar abierto creado por Anthropic en 2024 y adoptado por OpenAI, Google y Microsoft, que define cómo conectar un modelo de lenguaje con las herramientas internas de una aplicación. En NeuralOps, el usuario escribe una petición en lenguaje natural ("dime los clientes que no han pagado", "cuáles son las ventas del último mes"), la IA detecta la intención, elige la herramienta adecuada del catálogo, la ejecuta sobre la base de datos, recibe los datos crudos y los interpreta para devolver una respuesta humana. Es lo que diferencia un chatbot tradicional de un copiloto empresarial real.

**Cómo se usa (1/2).** Al entrar en la sección "MCP · Tool Calling", el usuario ve un panel de entrada a la izquierda con un campo de texto y ocho ejemplos rápidos pulsables. A la derecha encuentra el "Pipeline en vivo" y, debajo, la "Respuesta final al usuario". Si escribe "búscame los clientes que no han pagado" y pulsa "Ejecutar pipeline", la aplicación muestra tres tarjetas consecutivas con bordes de colores distintos. La primera tarjeta es la **detección de intención**: muestra el JSON con el nombre de la tool elegida (`consultar_facturas`), los argumentos construidos (`{"estado": "vencida"}`) y qué parser ha intervenido (Ollama estructurado o reglas regex como fallback).

**Cómo se usa (2/2).** La segunda tarjeta es la **ejecución de la herramienta**: muestra los datos crudos devueltos por la base de datos SQLite —en este caso, el listado de facturas vencidas con cliente, importe y fecha de vencimiento—. La tercera tarjeta es la **interpretación en lenguaje natural**, donde el modelo recibe los datos como contexto y genera una respuesta humana del estilo "Hay 9 facturas vencidas pertenecientes a 4 clientes, con un importe total de 18.450 € pendientes". Finalmente, esa respuesta final se destaca en un bloque grande con fondo degradado debajo del pipeline. El usuario puede repetir el flujo con cualquiera de los ocho ejemplos predefinidos o con texto libre.

**Tecnologías (1/2).** Toda la capa MCP está implementada en `app.py`. El catálogo de herramientas (`TOOLS`) es un diccionario Python donde cada entrada tiene una función, una descripción y un esquema de parámetros, exactamente como define la especificación MCP. Hay siete herramientas reales: buscar clientes, consultar facturas, obtener ventas, reservar cita, generar presupuesto, analizar tickets y top clientes. El parser de intenciones (`parse_intent`) funciona con doble vía: primero intenta usar Ollama enviándole un *system prompt* que le pide devolver un JSON con `{tool, args}`; si Ollama no está disponible o devuelve algo que no se puede parsear, se aplica un conjunto de reglas regex (`INTENT_RULES`) que cubren los casos típicos.

**Tecnologías (2/2).** Las herramientas se ejecutan directamente sobre la base de datos SQLite con consultas parametrizadas (sin riesgo de inyección SQL). La respuesta cruda se serializa a JSON, se trunca a un tamaño razonable y se inyecta como contexto en una segunda llamada al modelo, que se encarga de redactar el lenguaje natural. El frontend renderiza los tres pasos del pipeline con animaciones de aparición secuenciales, formato JSON con resaltado de sintaxis y métricas de latencia por paso. Todo el flujo —desde la pregunta hasta la respuesta— suele completarse en menos de un segundo con Ollama y en milisegundos con el motor de fallback.

**Cierre.** Esta parte cumple literalmente el enunciado del examen: el usuario formula una pregunta humana, la IA la transforma en una petición estructurada, el SaaS devuelve información, y la IA la interpreta y la devuelve en lenguaje natural. El pipeline es **visible y auditable**: cada paso se muestra con su detalle JSON, lo que permite al profesor verificar que no hay magia oculta. Además, la arquitectura es extensible: añadir una nueva herramienta consiste simplemente en escribir una función Python y registrarla en el diccionario `TOOLS`, manteniendo el patrón limpio que define MCP. Es por tanto un ejemplo realista, técnicamente sólido y visualmente impactante del concepto que se pide demostrar.

---

## Guion del vídeo (1-3 minutos)

| t | Qué mostrar | Qué decir |
|---|---|---|
| 0:00 | Sección MCP abierta | "Tercera parte, la más importante del examen: MCP, la conexión entre la IA y las herramientas del SaaS." |
| 0:12 | Pulsar el ejemplo "Búscame los clientes que no han pagado" | "Escribo en lenguaje natural. El sistema lanza el pipeline." |
| 0:25 | Mostrar paso 1 (detección de intención) | "Paso 1: la IA detecta la intención. Ha elegido la tool 'consultar_facturas' con el argumento estado=vencida." |
| 0:45 | Mostrar paso 2 (ejecución) | "Paso 2: ejecuta la herramienta sobre SQLite y me devuelve las facturas reales." |
| 1:05 | Mostrar paso 3 (interpretación) | "Paso 3: la IA recibe esos datos como contexto y los traduce a lenguaje humano." |
| 1:25 | Mostrar respuesta final destacada | "Aquí está la respuesta final, lista para enseñar al usuario del CRM." |
| 1:45 | Probar otro ejemplo: "Dame las ventas del último mes" | "Pruebo otro caso: ventas del último mes. Detecta 'obtener_ventas' con periodo=30." |
| 2:15 | Mostrar listado de herramientas a la izquierda | "Aquí tengo las 7 herramientas registradas. Añadir una nueva es solo registrar una función Python." |
| 2:40 | Cierre | "Es MCP de verdad: tool calling, intent detection, ejecución y reinterpretación. Todo auditable en pantalla." |
