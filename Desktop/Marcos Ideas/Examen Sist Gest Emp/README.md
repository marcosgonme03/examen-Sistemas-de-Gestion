# NeuralOps — Mini-SaaS de IA aplicada a Sistemas de Gestión Empresarial

Aplicación Flask unificada que demuestra las **4 competencias** del examen de
*Sistemas de Gestión Empresarial · 2.º trimestre*:

| # | Sección | Concepto | Ruta |
|---|---------|----------|------|
| 1 | Ollama + Modelos IA | Ejecución local de LLMs y comparativa técnica | `/parte1` |
| 2 | Entrenamiento de IA | RAG con dataset JSON propio (TF-IDF + few-shot) | `/parte2` |
| 3 | MCP · Tool Calling | NL → intent → tool → datos → respuesta humana | `/parte3` |
| 4 | IA Agéntica | Agente autónomo con planning, memoria y tools | `/parte4` |

> Cada sección se puede demostrar y grabar **por separado** desde la barra lateral.

---

## ⚡ Arranque rápido (3 pasos)

```bash
# 1. Instalar dependencias
pip install -r requirements.txt

# 2. (Opcional pero recomendado) instalar Ollama y el modelo
#    https://ollama.com/download
ollama pull llama3.1:8b-instruct-q4_0
ollama serve

# 3. Arrancar la aplicación
python app.py
```

Abre **http://localhost:5050** en el navegador.

> El servidor escucha en el puerto **5050** (configurado en `app.py`).

> 💡 **La app funciona aunque Ollama NO esté corriendo.** Activa un motor de
> fallback (reglas + plantillas) para que la demo siempre responda. El cartelito
> lateral indica el estado en tiempo real.

---

## 🧱 Stack técnico

- **Backend**: Python 3.10+ · Flask 3
- **Base de datos**: SQLite (auto-creada y sembrada al primer arranque)
- **Frontend**: HTML + CSS (sin frameworks) + JavaScript vanilla
- **IA local**: Ollama HTTP API (`http://localhost:11434`)
- **Modelo por defecto**: `llama3.1:8b-instruct-q4_0`
- **Sin dependencias pesadas**: nada de transformers, torch, langchain, etc.

---

## 📂 Estructura del proyecto

```
Examen Sist Gest Emp/
├── app.py                 # Toda la lógica del backend (rutas, tools, agente, RAG)
├── requirements.txt
├── neuralops.db           # SQLite (se crea sola al arrancar)
├── data/
│   └── dataset.json       # 14 pares Q/A para la sección de entrenamiento
├── templates/
│   ├── base.html          # Layout común con sidebar
│   ├── index.html         # Página principal
│   ├── ollama.html        # Parte 1
│   ├── training.html      # Parte 2
│   ├── mcp.html           # Parte 3
│   └── agent.html         # Parte 4
├── static/css/style.css   # Diseño dark profesional
└── docs/
    ├── parte1-texto.md
    ├── parte2-texto.md
    ├── parte3-texto.md
    ├── parte4-texto.md
    └── guion-video.md
```

---

## 🎬 Cómo grabar los 4 vídeos

Cada vídeo dura **1-3 minutos**. Sugerencia de guion en `docs/guion-video.md`.

1. Abre OBS y configura captura de pantalla del navegador.
2. Arranca `python app.py`.
3. Para cada parte, entra desde el menú lateral, pulsa el botón de "Ejemplo" o uno de los casos preparados, narra lo que ocurre en cada paso visible y termina mostrando la respuesta final.

---

## 🤖 ¿Qué hace cada parte? (resumen ejecutivo)

### Parte 1 — Ollama + Modelos
- Chat directo con cualquier modelo instalado.
- Métricas reales: latencia (ms), tokens/s aproximados.
- Modo **comparativa side-by-side** entre dos modelos.
- Tabla de catálogo con justificación técnica (RAM, velocidad, calidad, español).

### Parte 2 — Entrenamiento
- Dataset JSON de pares pregunta/respuesta (devoluciones, planes, integraciones…).
- Pulsa **"Entrenar"** → se indexa con TF-IDF.
- Pregunta **antes** (respuesta genérica) vs **después** (respuesta basada en TUS datos).
- Es RAG: la misma técnica que usan Notion, Copilot, ChatGPT con archivos.

### Parte 3 — MCP (clave del examen)
- 7 herramientas registradas (buscar clientes, facturas, ventas, citas, presupuestos, tickets, top clientes).
- El usuario escribe en natural; el sistema muestra el pipeline en 3 pasos visibles.
- Doble parser: **Ollama con prompt JSON estructurado** o **reglas regex** como fallback.

### Parte 4 — Agente
- Recibe una misión.
- Planifica (N pasos), ejecuta tools, mantiene memoria entre pasos.
- Realiza análisis (riesgo, ventas, prioridades).
- Termina entregando un **informe ejecutivo** redactado por la IA.

---

## 🗄️ Modelo de datos (SQLite)

7 tablas: `clientes`, `facturas`, `citas`, `tickets`, `productos`, `ventas`, `agente_log`.
Se siembra automáticamente con 12 clientes realistas, ~30 facturas, 6 tickets, 40 ventas.

---

## 🔧 Variables de entorno

| Variable | Por defecto | Descripción |
|---|---|---|
| `OLLAMA_HOST` | `http://localhost:11434` | URL del servicio Ollama |
| `OLLAMA_MODEL` | `llama3.1:8b-instruct-q4_0` | Modelo por defecto |

---

## ✅ Comprobación rápida

```bash
python -c "import app; app.init_db(); print('DB OK')"
curl http://localhost:5050/api/status
```

---

Autor: Marcos · Examen 2.º trimestre 2026
