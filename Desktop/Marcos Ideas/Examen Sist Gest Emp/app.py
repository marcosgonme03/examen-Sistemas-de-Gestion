"""
NeuralOps — Mini-SaaS de IA aplicada a Sistemas de Gestión Empresarial
=======================================================================
Aplicación unificada que cubre las 4 partes del examen:
  1. Ollama + Modelos IA
  2. Entrenamiento básico de IA (few-shot + RAG con embeddings TF-IDF)
  3. MCP — Conexión de IA a herramientas (Tool Calling)
  4. IA Agéntica — Agente autónomo con planificación, memoria y tools

Cada sección es independiente y puede demostrarse por separado.
Funciona con Ollama instalado (preferido) o con fallback offline para que
la demo siempre funcione.

Stack: Python 3 + Flask + SQLite + Ollama (http://localhost:11434)
Autor: Marcos · 2026
"""

from flask import Flask, render_template, request, jsonify, g
import sqlite3
import json
import os
import time
import re
import math
import random
import urllib.request
import urllib.error
from datetime import datetime, timedelta
from collections import Counter

# ----------------------------------------------------------------------
# Configuración
# ----------------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE = os.path.join(BASE_DIR, "neuralops.db")
DATASET_PATH = os.path.join(BASE_DIR, "data", "dataset.json")
OLLAMA_HOST = os.environ.get("OLLAMA_HOST", "http://localhost:11434")
DEFAULT_MODEL = os.environ.get("OLLAMA_MODEL", "llama3.2:3b")

app = Flask(__name__, static_folder="static", template_folder="templates")
app.config["JSON_AS_ASCII"] = False


# ----------------------------------------------------------------------
# Base de datos (SQLite)
# ----------------------------------------------------------------------
def get_db():
    db = getattr(g, "_database", None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
        db.row_factory = sqlite3.Row
    return db


@app.teardown_appcontext
def close_db(exception):
    db = getattr(g, "_database", None)
    if db is not None:
        db.close()


def init_db():
    """Crea tablas y siembra datos realistas si no existen."""
    conn = sqlite3.connect(DATABASE)
    cur = conn.cursor()
    cur.executescript(
        """
        CREATE TABLE IF NOT EXISTS clientes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            email TEXT,
            telefono TEXT,
            sector TEXT,
            ciudad TEXT,
            estado TEXT DEFAULT 'activo',
            valor_anual REAL DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS facturas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cliente_id INTEGER NOT NULL,
            numero TEXT,
            fecha TEXT,
            vencimiento TEXT,
            importe REAL,
            estado TEXT,
            FOREIGN KEY(cliente_id) REFERENCES clientes(id)
        );

        CREATE TABLE IF NOT EXISTS citas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cliente_id INTEGER,
            fecha TEXT,
            hora TEXT,
            asunto TEXT,
            estado TEXT DEFAULT 'programada'
        );

        CREATE TABLE IF NOT EXISTS tickets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cliente_id INTEGER,
            asunto TEXT,
            descripcion TEXT,
            prioridad TEXT,
            estado TEXT,
            fecha_apertura TEXT
        );

        CREATE TABLE IF NOT EXISTS productos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT,
            categoria TEXT,
            precio REAL,
            stock INTEGER
        );

        CREATE TABLE IF NOT EXISTS ventas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cliente_id INTEGER,
            producto_id INTEGER,
            cantidad INTEGER,
            total REAL,
            fecha TEXT
        );

        CREATE TABLE IF NOT EXISTS agente_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            mision TEXT,
            paso INTEGER,
            tipo TEXT,
            contenido TEXT,
            timestamp TEXT
        );
        """
    )

    # Sembrar solo si la tabla está vacía
    cur.execute("SELECT COUNT(*) FROM clientes")
    if cur.fetchone()[0] == 0:
        _seed(cur)

    conn.commit()
    conn.close()


def _seed(cur):
    """Datos realistas para una demo creíble."""
    clientes = [
        ("Innovatech Solutions", "contacto@innovatech.es", "911234567", "Tecnología", "Madrid", "activo", 45000),
        ("Pastelería Dulce Hogar", "info@dulcehogar.es", "964552211", "Alimentación", "Valencia", "activo", 12500),
        ("Construcciones Mediterráneo", "admin@constmed.com", "961445566", "Construcción", "Valencia", "moroso", 89000),
        ("Clínica Dental Sonrisa", "hola@cdsonrisa.es", "912458877", "Salud", "Madrid", "activo", 22000),
        ("Bufete García & Asociados", "info@bufetegarcia.com", "933221144", "Legal", "Barcelona", "activo", 35000),
        ("Talleres Mecánicos JR", "tjr@email.com", "954112233", "Automoción", "Sevilla", "moroso", 18000),
        ("Logística Express SL", "ventas@logexpress.es", "915566778", "Transporte", "Madrid", "activo", 67000),
        ("Restaurante La Brasa", "reservas@labrasa.com", "971334455", "Hostelería", "Palma", "activo", 9500),
        ("Academia FormaPlus", "secretaria@formaplus.es", "983221199", "Educación", "Valladolid", "activo", 28000),
        ("Distribuciones del Norte", "compras@distnorte.com", "944112233", "Distribución", "Bilbao", "moroso", 54000),
        ("Inmobiliaria Casanova", "info@casanova.es", "933445566", "Inmobiliaria", "Barcelona", "activo", 41000),
        ("Estudio de Arquitectura M&V", "estudio@myv.es", "915881234", "Arquitectura", "Madrid", "activo", 31000),
    ]
    cur.executemany(
        "INSERT INTO clientes (nombre,email,telefono,sector,ciudad,estado,valor_anual) VALUES (?,?,?,?,?,?,?)",
        clientes,
    )

    hoy = datetime.now()
    facturas = []
    for cid in range(1, len(clientes) + 1):
        for n in range(random.randint(1, 4)):
            dias = random.randint(-90, 60)
            fecha = (hoy - timedelta(days=random.randint(0, 120))).strftime("%Y-%m-%d")
            venc = (hoy + timedelta(days=dias)).strftime("%Y-%m-%d")
            estado = random.choices(
                ["pagada", "pendiente", "vencida"], weights=[5, 3, 2]
            )[0]
            # Coherencia: clientes morosos tienden a tener facturas vencidas
            if clientes[cid - 1][5] == "moroso" and random.random() < 0.7:
                estado = "vencida"
                venc = (hoy - timedelta(days=random.randint(15, 90))).strftime("%Y-%m-%d")
            importe = round(random.uniform(200, 8000), 2)
            facturas.append(
                (cid, f"F-2026-{cid:03d}{n:02d}", fecha, venc, importe, estado)
            )
    cur.executemany(
        "INSERT INTO facturas (cliente_id,numero,fecha,vencimiento,importe,estado) VALUES (?,?,?,?,?,?)",
        facturas,
    )

    productos = [
        ("Licencia Anual ERP", "Software", 1200, 999),
        ("Hora de Consultoría", "Servicios", 85, 999),
        ("Módulo CRM Premium", "Software", 600, 999),
        ("Soporte Técnico 24/7", "Servicios", 350, 999),
        ("Migración de Datos", "Servicios", 1800, 999),
        ("Formación in-house (día)", "Formación", 450, 999),
    ]
    cur.executemany(
        "INSERT INTO productos (nombre,categoria,precio,stock) VALUES (?,?,?,?)", productos
    )

    ventas = []
    for _ in range(40):
        cid = random.randint(1, len(clientes))
        pid = random.randint(1, len(productos))
        cant = random.randint(1, 5)
        total = round(productos[pid - 1][2] * cant, 2)
        fecha = (hoy - timedelta(days=random.randint(0, 90))).strftime("%Y-%m-%d")
        ventas.append((cid, pid, cant, total, fecha))
    cur.executemany(
        "INSERT INTO ventas (cliente_id,producto_id,cantidad,total,fecha) VALUES (?,?,?,?,?)",
        ventas,
    )

    tickets = [
        (1, "Error al exportar a PDF", "El botón de exportar facturas no responde", "alta", "abierto"),
        (3, "Solicitud de nueva integración", "Quieren conectar con su sistema de nómina", "media", "en_proceso"),
        (5, "Caída del servicio", "El sistema estuvo caído 20 min ayer", "alta", "resuelto"),
        (8, "Petición de mejora UI", "Quieren modo oscuro", "baja", "abierto"),
        (2, "Olvido de contraseña", "No puede acceder", "media", "resuelto"),
        (7, "Cálculo de IVA incorrecto", "En facturas con descuento", "alta", "abierto"),
    ]
    for cid, asunto, desc, prio, est in tickets:
        cur.execute(
            "INSERT INTO tickets (cliente_id,asunto,descripcion,prioridad,estado,fecha_apertura) VALUES (?,?,?,?,?,?)",
            (cid, asunto, desc, prio, est, hoy.strftime("%Y-%m-%d")),
        )


# ----------------------------------------------------------------------
# Cliente Ollama (con fallback)
# ----------------------------------------------------------------------
def ollama_available():
    """Comprueba si Ollama está corriendo."""
    try:
        req = urllib.request.Request(f"{OLLAMA_HOST}/api/tags")
        with urllib.request.urlopen(req, timeout=1) as r:
            return r.status == 200
    except Exception:
        return False


def ollama_list_models():
    try:
        with urllib.request.urlopen(f"{OLLAMA_HOST}/api/tags", timeout=2) as r:
            data = json.loads(r.read())
            return [m["name"] for m in data.get("models", [])]
    except Exception:
        return []


def detect_best_model():
    """Auto-detecta el mejor modelo instalado si DEFAULT_MODEL no existe."""
    global DEFAULT_MODEL
    if not ollama_available():
        return DEFAULT_MODEL
    installed = ollama_list_models()
    if not installed:
        return DEFAULT_MODEL
    if DEFAULT_MODEL in installed:
        return DEFAULT_MODEL
    # Preferencia por familias buenas en espanol y equilibradas
    preferencias = ["llama3.1", "llama3.2", "llama3", "qwen2.5", "qwen2",
                    "mistral", "gemma2", "phi3", "deepseek"]
    for pref in preferencias:
        for m in installed:
            if pref in m.lower():
                DEFAULT_MODEL = m
                print(f"[auto-detect] Modelo cambiado a: {m}")
                return m
    DEFAULT_MODEL = installed[0]
    print(f"[auto-detect] Usando primer modelo disponible: {installed[0]}")
    return installed[0]


def ollama_generate(prompt, model=None, system=None, temperature=0.3,
                    max_tokens=350, num_ctx=2048, timeout=30):
    """
    Genera respuesta con Ollama. Devuelve (texto, ms, ok).
    Optimizado para velocidad:
      - num_predict acota la longitud de salida (más rápido)
      - num_ctx reducido a 2048 (suficiente para esta app, mucho más rápido)
      - keep_alive=10m mantiene el modelo en RAM entre peticiones
      - top_k / top_p ajustados para acelerar el sampling
      - timeout 30 s por defecto (en lugar de 60)
    """
    model = model or DEFAULT_MODEL
    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False,
        "keep_alive": "10m",
        "options": {
            "temperature": temperature,
            "num_predict": max_tokens,
            "num_ctx": num_ctx,
            "top_k": 30,
            "top_p": 0.85,
            "repeat_penalty": 1.1,
        },
    }
    if system:
        payload["system"] = system
    t0 = time.time()
    try:
        req = urllib.request.Request(
            f"{OLLAMA_HOST}/api/generate",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(req, timeout=timeout) as r:
            data = json.loads(r.read())
            elapsed = int((time.time() - t0) * 1000)
            return data.get("response", "").strip(), elapsed, True
    except Exception as e:
        elapsed = int((time.time() - t0) * 1000)
        return f"[Ollama no disponible: {e}]", elapsed, False


def smart_response(prompt, context=None, system=None):
    """
    Intenta usar Ollama; si no está, usa un fallback determinista basado en
    plantillas + el contexto recibido. Así la app SIEMPRE responde.
    """
    text, ms, ok = ollama_generate(
        prompt if not context else f"Contexto:\n{context}\n\nPregunta:\n{prompt}",
        system=system,
    )
    if ok:
        return text, ms, "ollama", DEFAULT_MODEL
    # Fallback: usa el contexto si lo hay
    fb = _fallback_response(prompt, context)
    return fb, ms, "fallback", "rules-engine"


def _fallback_response(prompt, context):
    if context:
        return (
            f"He revisado los datos disponibles. Resumen de la consulta:\n\n"
            f"{context[:600]}\n\n"
            f"(Respuesta generada por el motor de fallback; arranca Ollama para una"
            f" respuesta en lenguaje natural más elaborada.)"
        )
    return (
        "El servicio de IA local (Ollama) no está disponible en este momento."
        " La aplicación sigue funcionando con un motor de reglas; arranca"
        " `ollama serve` y vuelve a intentarlo para respuestas más naturales."
    )


# ----------------------------------------------------------------------
# Catálogo de modelos para la sección 1 (justificación técnica)
# ----------------------------------------------------------------------
MODEL_CATALOG = {
    "llama3.2:3b": {
        "familia": "Meta · Llama 3.2",
        "params": "3B",
        "ram": "~2 GB",
        "vel": "muy rápido (2-4 s)",
        "calidad": "alta",
        "uso": "Modelo elegido: equilibrio óptimo entre velocidad y calidad para demo en vivo.",
        "score": {"velocidad": 9, "calidad": 8, "ram": 9, "español": 8},
        "recomendado": True,
    },
    "llama3.2:1b": {
        "familia": "Meta · Llama 3.2",
        "params": "1B",
        "ram": "~1 GB",
        "vel": "instantáneo (<1 s)",
        "calidad": "media",
        "uso": "Máxima velocidad. Útil si la máquina es muy modesta.",
        "score": {"velocidad": 10, "calidad": 6, "ram": 10, "español": 7},
    },
    "llama3.1:8b-instruct-q4_0": {
        "familia": "Meta · Llama 3.1",
        "params": "8B",
        "ram": "~6 GB",
        "vel": "lento en CPU (8-15 s)",
        "calidad": "muy alta",
        "uso": "Mejor calidad de respuesta, pero lento para grabaciones en vivo.",
        "score": {"velocidad": 6, "calidad": 9, "ram": 6, "español": 8},
    },
    "mistral:7b-instruct-q4_0": {
        "familia": "Mistral AI",
        "params": "7B",
        "ram": "~5 GB",
        "vel": "muy rápido",
        "calidad": "alta",
        "uso": "Razonamiento, código, instrucciones cortas. Muy eficiente.",
        "score": {"velocidad": 9, "calidad": 8, "ram": 8, "español": 7},
    },
    "phi3:mini": {
        "familia": "Microsoft Phi-3",
        "params": "3.8B",
        "ram": "~2.5 GB",
        "vel": "extremadamente rápido",
        "calidad": "media-alta",
        "uso": "Demos en máquinas modestas, latencia baja.",
        "score": {"velocidad": 10, "calidad": 6, "ram": 10, "español": 6},
    },
    "gemma2:2b": {
        "familia": "Google Gemma 2",
        "params": "2B",
        "ram": "~2 GB",
        "vel": "extremadamente rápido",
        "calidad": "media",
        "uso": "Respuestas cortas, edge devices.",
        "score": {"velocidad": 10, "calidad": 5, "ram": 10, "español": 5},
    },
    "qwen2.5:7b-instruct-q4_0": {
        "familia": "Alibaba Qwen 2.5",
        "params": "7B",
        "ram": "~5 GB",
        "vel": "rápido",
        "calidad": "muy alta",
        "uso": "Multilingüe, código, razonamiento. Excelente en español.",
        "score": {"velocidad": 8, "calidad": 9, "ram": 8, "español": 9},
    },
    "deepseek-r1:7b": {
        "familia": "DeepSeek",
        "params": "7B",
        "ram": "~5 GB",
        "vel": "medio",
        "calidad": "muy alta (razonamiento)",
        "uso": "Razonamiento paso-a-paso, matemáticas, análisis.",
        "score": {"velocidad": 6, "calidad": 9, "ram": 8, "español": 7},
    },
}


# ----------------------------------------------------------------------
# Sección 2 — "Entrenamiento" mediante RAG con TF-IDF (real, no fake)
# ----------------------------------------------------------------------
def _tokenize(text):
    return re.findall(r"[a-záéíóúüñ0-9]+", text.lower())


class TFIDFIndex:
    """Índice TF-IDF mínimo y honesto. Sin librerías externas."""

    def __init__(self):
        self.docs = []            # lista de dicts {q, a, tags, tokens}
        self.df = Counter()       # document frequency por token
        self.N = 0
        self.trained = False

    def fit(self, dataset):
        self.docs = []
        self.df = Counter()
        for item in dataset:
            tokens = _tokenize(item["pregunta"] + " " + " ".join(item.get("tags", [])))
            self.docs.append(
                {
                    "pregunta": item["pregunta"],
                    "respuesta": item["respuesta"],
                    "tags": item.get("tags", []),
                    "tokens": tokens,
                    "tf": Counter(tokens),
                }
            )
            for t in set(tokens):
                self.df[t] += 1
        self.N = len(self.docs)
        self.trained = True

    def _idf(self, t):
        return math.log((self.N + 1) / (self.df.get(t, 0) + 1)) + 1

    def query(self, q, k=2):
        if not self.trained or self.N == 0:
            return []
        q_tokens = _tokenize(q)
        q_tf = Counter(q_tokens)
        results = []
        for doc in self.docs:
            score = 0.0
            for t, freq in q_tf.items():
                if t in doc["tf"]:
                    score += freq * doc["tf"][t] * self._idf(t)
            if score > 0:
                results.append((score, doc))
        results.sort(key=lambda x: x[0], reverse=True)
        return results[:k]


TRAINING_INDEX = TFIDFIndex()


def load_dataset():
    if not os.path.exists(DATASET_PATH):
        return []
    with open(DATASET_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


# ----------------------------------------------------------------------
# Sección 3 — Registro de HERRAMIENTAS (MCP / Tool calling)
# ----------------------------------------------------------------------
def tool_search_clients(filters=None):
    db = get_db()
    sql = "SELECT id,nombre,sector,ciudad,estado,valor_anual FROM clientes WHERE 1=1"
    params = []
    if filters:
        if filters.get("estado"):
            sql += " AND estado = ?"
            params.append(filters["estado"])
        if filters.get("sector"):
            sql += " AND sector LIKE ?"
            params.append(f"%{filters['sector']}%")
        if filters.get("ciudad"):
            sql += " AND ciudad LIKE ?"
            params.append(f"%{filters['ciudad']}%")
    rows = db.execute(sql, params).fetchall()
    return [dict(r) for r in rows]


def tool_get_invoices(estado=None, cliente_id=None):
    db = get_db()
    sql = """
        SELECT f.id, f.numero, f.fecha, f.vencimiento, f.importe, f.estado,
               c.nombre AS cliente
        FROM facturas f
        JOIN clientes c ON c.id = f.cliente_id
        WHERE 1=1
    """
    params = []
    if estado:
        sql += " AND f.estado = ?"
        params.append(estado)
    if cliente_id:
        sql += " AND f.cliente_id = ?"
        params.append(cliente_id)
    sql += " ORDER BY f.vencimiento DESC LIMIT 30"
    rows = get_db().execute(sql, params).fetchall()
    return [dict(r) for r in rows]


def tool_get_sales(periodo_dias=30):
    db = get_db()
    desde = (datetime.now() - timedelta(days=periodo_dias)).strftime("%Y-%m-%d")
    rows = db.execute(
        """SELECT v.fecha, v.total, c.nombre AS cliente, p.nombre AS producto
           FROM ventas v
           JOIN clientes c ON c.id = v.cliente_id
           JOIN productos p ON p.id = v.producto_id
           WHERE v.fecha >= ?
           ORDER BY v.fecha DESC""",
        (desde,),
    ).fetchall()
    data = [dict(r) for r in rows]
    total = sum(r["total"] for r in data)
    return {"periodo_dias": periodo_dias, "total": round(total, 2), "ventas": data}


def tool_book_appointment(cliente_id, fecha, hora, asunto):
    db = get_db()
    cur = db.execute(
        "INSERT INTO citas (cliente_id,fecha,hora,asunto) VALUES (?,?,?,?)",
        (cliente_id, fecha, hora, asunto),
    )
    db.commit()
    return {
        "id": cur.lastrowid,
        "cliente_id": cliente_id,
        "fecha": fecha,
        "hora": hora,
        "asunto": asunto,
        "estado": "programada",
    }


def tool_generate_quote(cliente_id, productos_ids):
    db = get_db()
    cliente = db.execute("SELECT nombre FROM clientes WHERE id=?", (cliente_id,)).fetchone()
    if not cliente:
        return {"error": "Cliente no encontrado"}
    items = []
    total = 0.0
    for pid in productos_ids:
        p = db.execute("SELECT * FROM productos WHERE id=?", (pid,)).fetchone()
        if p:
            items.append(dict(p))
            total += p["precio"]
    return {
        "cliente": cliente["nombre"],
        "items": items,
        "subtotal": round(total, 2),
        "iva": round(total * 0.21, 2),
        "total": round(total * 1.21, 2),
        "fecha": datetime.now().strftime("%Y-%m-%d"),
    }


def tool_analyze_tickets():
    db = get_db()
    rows = db.execute(
        """SELECT t.*, c.nombre AS cliente
           FROM tickets t LEFT JOIN clientes c ON c.id = t.cliente_id"""
    ).fetchall()
    data = [dict(r) for r in rows]
    by_estado = Counter(r["estado"] for r in data)
    by_prio = Counter(r["prioridad"] for r in data)
    return {
        "total": len(data),
        "por_estado": dict(by_estado),
        "por_prioridad": dict(by_prio),
        "tickets": data,
    }


def tool_top_clients(limit=5):
    db = get_db()
    rows = db.execute(
        """SELECT c.nombre, c.sector, SUM(v.total) AS total_ventas
           FROM ventas v JOIN clientes c ON c.id = v.cliente_id
           GROUP BY c.id ORDER BY total_ventas DESC LIMIT ?""",
        (limit,),
    ).fetchall()
    return [dict(r) for r in rows]


# Catálogo MCP (esquema tipo function-calling)
TOOLS = {
    "buscar_clientes": {
        "fn": tool_search_clients,
        "descripcion": "Busca clientes por estado, sector o ciudad",
        "params": {"filters": "objeto con estado/sector/ciudad opcionales"},
    },
    "consultar_facturas": {
        "fn": tool_get_invoices,
        "descripcion": "Lista facturas filtradas por estado o cliente",
        "params": {"estado": "pagada|pendiente|vencida", "cliente_id": "int"},
    },
    "obtener_ventas": {
        "fn": tool_get_sales,
        "descripcion": "Devuelve ventas de los últimos N días",
        "params": {"periodo_dias": "int"},
    },
    "reservar_cita": {
        "fn": tool_book_appointment,
        "descripcion": "Crea una cita para un cliente",
        "params": {"cliente_id": "int", "fecha": "YYYY-MM-DD", "hora": "HH:MM", "asunto": "str"},
    },
    "generar_presupuesto": {
        "fn": tool_generate_quote,
        "descripcion": "Genera un presupuesto con productos para un cliente",
        "params": {"cliente_id": "int", "productos_ids": "lista de int"},
    },
    "analizar_tickets": {
        "fn": tool_analyze_tickets,
        "descripcion": "Analiza incidencias por estado y prioridad",
        "params": {},
    },
    "top_clientes": {
        "fn": tool_top_clients,
        "descripcion": "Devuelve los clientes con más facturación",
        "params": {"limit": "int"},
    },
}


# ----------------------------------------------------------------------
# Intent Parser — convierte lenguaje natural en llamada de herramienta
# Doble vía: (1) Ollama con prompt estructurado JSON  (2) reglas regex
# ----------------------------------------------------------------------
INTENT_RULES = [
    # (regex, tool, args_builder)
    (r"\b(morosos|no han pagado|impago|deudores|vencidas?)\b",
     "consultar_facturas", lambda m, t: {"estado": "vencida"}),
    (r"\b(facturas? pendientes?|pendientes? de pago)\b",
     "consultar_facturas", lambda m, t: {"estado": "pendiente"}),
    (r"\b(facturas? pagadas?)\b",
     "consultar_facturas", lambda m, t: {"estado": "pagada"}),
    (r"\b(ventas?( del)?( último| ultimo)? mes| ventas del mes)\b",
     "obtener_ventas", lambda m, t: {"periodo_dias": 30}),
    (r"\b(ventas? de la semana|últimos 7 días)\b",
     "obtener_ventas", lambda m, t: {"periodo_dias": 7}),
    (r"\b(top|mejores) clientes?\b",
     "top_clientes", lambda m, t: {"limit": 5}),
    (r"\b(tickets?|incidencias?|reclamaciones?)\b",
     "analizar_tickets", lambda m, t: {}),
    (r"\b(clientes? de (madrid|barcelona|valencia|sevilla|bilbao|palma|valladolid))\b",
     "buscar_clientes", lambda m, t: {"filters": {"ciudad": m.group(2).capitalize()}}),
    (r"\b(clientes? activos?)\b",
     "buscar_clientes", lambda m, t: {"filters": {"estado": "activo"}}),
    (r"\b(clientes? morosos?)\b",
     "buscar_clientes", lambda m, t: {"filters": {"estado": "moroso"}}),
    (r"\b(presupuesto|cotización|cotizacion)\b.*cliente\s+(\d+)",
     "generar_presupuesto",
     lambda m, t: {"cliente_id": int(m.group(2)), "productos_ids": [1, 2]}),
    (r"\bcita\b.*cliente\s+(\d+)",
     "reservar_cita",
     lambda m, t: {"cliente_id": int(m.group(1)),
                   "fecha": (datetime.now()+timedelta(days=3)).strftime("%Y-%m-%d"),
                   "hora": "10:00", "asunto": "Reunión comercial"}),
]


def parse_intent(text):
    """
    Devuelve (tool_name, args, motivo).
    Estrategia rápida: primero reglas regex (instantáneo). Solo si NADA
    matchea recurrimos a Ollama. Esto elimina ~5-10 s de latencia por
    cada consulta MCP cuando las reglas son suficientes (caso común).
    """
    t = text.lower()
    # Intento 1: reglas regex (instantáneo, cubre la mayoría de casos)
    for pattern, tool, builder in INTENT_RULES:
        m = re.search(pattern, t, re.IGNORECASE)
        if m:
            try:
                args = builder(m, t)
            except Exception:
                args = {}
            return tool, args, "rule-based-parser"

    # Intento 2: Ollama solo si las reglas no encontraron match
    if ollama_available():
        sys_prompt = (
            "Eres un parser de intenciones. Dada una frase, devuelve SOLO un JSON "
            "con la forma {\"tool\": <nombre>, \"args\": {...}}. Herramientas: "
            + ", ".join(TOOLS.keys())
            + ". Si no hay match claro, usa tool=null. Responde SOLO el JSON."
        )
        raw, _, ok = ollama_generate(
            text, system=sys_prompt, temperature=0.0,
            max_tokens=120, num_ctx=1024, timeout=10
        )
        if ok:
            m = re.search(r"\{.*\}", raw, re.S)
            if m:
                try:
                    obj = json.loads(m.group(0))
                    if obj.get("tool") in TOOLS:
                        return obj["tool"], obj.get("args", {}), "ollama-intent-parser"
                except Exception:
                    pass
    return None, {}, "no-match"


# ----------------------------------------------------------------------
# RUTAS — Páginas
# ----------------------------------------------------------------------
@app.route("/")
def home():
    return render_template("index.html", ollama_ok=ollama_available())


@app.route("/parte1")
def parte1():
    return render_template(
        "ollama.html",
        models=MODEL_CATALOG,
        installed=ollama_list_models(),
        ollama_ok=ollama_available(),
    )


@app.route("/parte2")
def parte2():
    dataset = load_dataset()
    return render_template(
        "training.html", dataset=dataset, trained=TRAINING_INDEX.trained
    )


@app.route("/parte3")
def parte3():
    return render_template(
        "mcp.html",
        tools=[{"name": k, **{x: v[x] for x in ("descripcion", "params")}} for k, v in TOOLS.items()],
    )


@app.route("/parte4")
def parte4():
    return render_template("agent.html")


# ----------------------------------------------------------------------
# Visor de código fuente y base de datos (para la grabación del vídeo)
# ----------------------------------------------------------------------
SOURCE_FILES = [
    ("app.py", "Python · backend completo"),
    ("templates/base.html", "HTML · layout"),
    ("templates/ollama.html", "HTML · Parte 1"),
    ("templates/training.html", "HTML · Parte 2"),
    ("templates/mcp.html", "HTML · Parte 3"),
    ("templates/agent.html", "HTML · Parte 4"),
    ("static/css/style.css", "CSS · diseño"),
    ("data/dataset.json", "Dataset entrenamiento"),
]


@app.route("/codigo")
def codigo():
    target = request.args.get("f", "app.py")
    safe = [f[0] for f in SOURCE_FILES]
    if target not in safe:
        target = "app.py"
    path = os.path.join(BASE_DIR, target)
    code = ""
    try:
        with open(path, "r", encoding="utf-8") as fh:
            code = fh.read()
    except Exception as e:
        code = f"# Error: {e}"
    return render_template("codigo.html", files=SOURCE_FILES, current=target, code=code, lines=len(code.splitlines()))


@app.route("/bd")
def bd():
    db = get_db()
    tablas = ["clientes", "facturas", "productos", "ventas", "tickets", "citas"]
    data = {}
    for t in tablas:
        rows = db.execute(f"SELECT * FROM {t} LIMIT 50").fetchall()
        count = db.execute(f"SELECT COUNT(*) AS c FROM {t}").fetchone()["c"]
        data[t] = {
            "columnas": rows[0].keys() if rows else [],
            "filas": [dict(r) for r in rows],
            "total": count,
        }
    return render_template("bd.html", data=data)


# ----------------------------------------------------------------------
# API — Parte 1: Ollama
# ----------------------------------------------------------------------
@app.route("/api/ollama/chat", methods=["POST"])
def api_ollama_chat():
    data = request.get_json(force=True)
    prompt = data.get("prompt", "")
    model = data.get("model", DEFAULT_MODEL)
    text, ms, ok = ollama_generate(prompt, model=model)
    return jsonify({
        "respuesta": text,
        "ms": ms,
        "ok": ok,
        "modelo": model,
        "tokens_por_segundo_aprox": round(len(text.split()) / max(ms/1000, 0.01), 2),
    })


@app.route("/api/ollama/compare", methods=["POST"])
def api_ollama_compare():
    data = request.get_json(force=True)
    prompt = data.get("prompt", "")
    models = data.get("models", ["llama3.1:8b-instruct-q4_0", "mistral:7b-instruct-q4_0"])
    out = []
    for m in models:
        text, ms, ok = ollama_generate(prompt, model=m)
        out.append({"modelo": m, "respuesta": text, "ms": ms, "ok": ok})
    return jsonify({"resultados": out})


# ----------------------------------------------------------------------
# API — Parte 2: Entrenamiento
# ----------------------------------------------------------------------
@app.route("/api/training/ask", methods=["POST"])
def api_training_ask():
    data = request.get_json(force=True)
    pregunta = data.get("pregunta", "")
    fase = data.get("fase", "antes")  # antes | despues
    if fase == "antes" or not TRAINING_INDEX.trained:
        # SIN entrenar: pregunta directa al modelo (o fallback)
        sys = ("Eres un asistente genérico. Responde en 2-3 frases breves."
               " Si no tienes información específica del cliente, dilo claramente.")
        text, ms, ok = ollama_generate(
            pregunta, system=sys, temperature=0.4,
            max_tokens=160, num_ctx=1024, timeout=20
        )
        if not ok:
            text = _fallback_response(pregunta, None)
            src = "fallback"
        else:
            src = "ollama"
        return jsonify({
            "fase": "antes",
            "respuesta": text,
            "contexto_usado": None,
            "ms": ms,
            "fuente": src,
        })
    # DESPUÉS de entrenar: recupera contexto y pregunta con él (RAG)
    matches = TRAINING_INDEX.query(pregunta, k=2)
    if not matches:
        return jsonify({
            "fase": "despues",
            "respuesta": "(Sin documentos relevantes en el dataset)",
            "contexto_usado": None,
            "ms": 0,
            "fuente": "rag",
        })
    contexto = "\n---\n".join(
        f"P: {d['pregunta']}\nR: {d['respuesta']}" for _, d in matches
    )
    sys = ("Eres un asistente entrenado con datos internos de la empresa. Responde"
           " usando EXACTAMENTE la información del contexto. Máximo 4 frases.")
    text, ms, ok = ollama_generate(
        f"Contexto interno:\n{contexto}\n\nPregunta: {pregunta}",
        system=sys, temperature=0.3, max_tokens=220, num_ctx=2048, timeout=25,
    )
    if not ok:
        text = _fallback_response(pregunta, contexto)
        src = "fallback"
    else:
        src = "ollama"
    return jsonify({
        "fase": "despues",
        "respuesta": text,
        "contexto_usado": [{"score": round(s, 3), "doc": d["pregunta"]} for s, d in matches],
        "ms": ms,
        "fuente": src,
    })


@app.route("/api/training/train", methods=["POST"])
def api_training_train():
    dataset = load_dataset()
    t0 = time.time()
    TRAINING_INDEX.fit(dataset)
    return jsonify({
        "ok": True,
        "documentos_indexados": TRAINING_INDEX.N,
        "tokens_unicos": len(TRAINING_INDEX.df),
        "tiempo_ms": int((time.time() - t0) * 1000),
        "metodo": "TF-IDF + recuperación semántica + few-shot prompting (RAG)",
    })


@app.route("/api/training/reset", methods=["POST"])
def api_training_reset():
    TRAINING_INDEX.trained = False
    TRAINING_INDEX.docs = []
    return jsonify({"ok": True})


# ----------------------------------------------------------------------
# API — Parte 3: MCP
# ----------------------------------------------------------------------
@app.route("/api/mcp/run", methods=["POST"])
def api_mcp_run():
    data = request.get_json(force=True)
    pregunta = data.get("pregunta", "").strip()
    pasos = []

    # Paso 1 — Detección de intención
    t0 = time.time()
    tool, args, parser = parse_intent(pregunta)
    pasos.append({
        "paso": 1,
        "titulo": "Detección de intención",
        "detalle": {"tool": tool, "args": args, "parser": parser},
        "ms": int((time.time() - t0) * 1000),
    })

    if not tool:
        pasos.append({
            "paso": 2,
            "titulo": "No se ha podido mapear a una herramienta",
            "detalle": {"sugerencia": "Prueba con 'clientes morosos', 'ventas del mes', 'tickets'..."}
        })
        return jsonify({"pasos": pasos, "respuesta_final": "No reconozco esa instrucción. Prueba con un ejemplo de la barra lateral."})

    # Paso 2 — Ejecución de herramienta
    t0 = time.time()
    try:
        resultado = TOOLS[tool]["fn"](**args)
    except TypeError:
        # firmas no exactas: intentamos con dict desempaquetado
        resultado = TOOLS[tool]["fn"](args) if args else TOOLS[tool]["fn"]()
    pasos.append({
        "paso": 2,
        "titulo": f"Ejecución de herramienta: {tool}",
        "detalle": resultado if isinstance(resultado, (dict, list)) else {"resultado": resultado},
        "ms": int((time.time() - t0) * 1000),
    })

    # Paso 3 — Interpretación a lenguaje natural (acotada en longitud
    # y contexto para que la respuesta llegue en pocos segundos)
    t0 = time.time()
    contexto = json.dumps(resultado, ensure_ascii=False, indent=2)[:1200]
    sys = ("Eres un asistente empresarial. Resume el resultado en 2-3 frases breves"
           " en español, sin código JSON, con datos concretos. Máximo 80 palabras.")
    text_resp, ms_ia, ok_ia = ollama_generate(
        f"Pregunta: '{pregunta}'. Datos:\n{contexto}\n\nResume en 2-3 frases.",
        system=sys, temperature=0.3, max_tokens=180, num_ctx=2048, timeout=25,
    )
    if ok_ia:
        respuesta_final, src = text_resp, "ollama"
    else:
        respuesta_final = _fallback_response(pregunta, contexto)
        src = "fallback"
    pasos.append({
        "paso": 3,
        "titulo": "Interpretación en lenguaje natural",
        "detalle": {"fuente": src, "ms": ms_ia},
        "ms": ms_ia,
    })

    return jsonify({"pasos": pasos, "respuesta_final": respuesta_final, "herramienta": tool})


# ----------------------------------------------------------------------
# API — Parte 4: Agente autónomo
# ----------------------------------------------------------------------
def _agent_plan(mision):
    """Genera un plan de pasos según la misión (heurístico + IA)."""
    m = mision.lower()
    if "riesgo" in m or "impago" in m or "moros" in m:
        return [
            ("buscar_clientes", {"filters": {"estado": "moroso"}}, "Identificar clientes en estado moroso"),
            ("consultar_facturas", {"estado": "vencida"}, "Obtener todas las facturas vencidas"),
            ("__analyze_risk__", {}, "Calcular puntuación de riesgo cruzando datos"),
            ("__generate_report__", {}, "Generar informe ejecutivo final"),
        ]
    if "venta" in m and ("informe" in m or "report" in m or "analiz" in m):
        return [
            ("obtener_ventas", {"periodo_dias": 30}, "Recuperar ventas del último mes"),
            ("top_clientes", {"limit": 5}, "Identificar top 5 clientes por facturación"),
            ("__analyze_sales__", {}, "Detectar tendencias y outliers"),
            ("__generate_report__", {}, "Redactar informe de ventas"),
        ]
    if "ticket" in m or "incidencia" in m or "soporte" in m:
        return [
            ("analizar_tickets", {}, "Cargar todos los tickets abiertos"),
            ("__prioritize__", {}, "Priorizar por prioridad y antigüedad"),
            ("__generate_report__", {}, "Plan de acción para soporte"),
        ]
    # Plan genérico
    return [
        ("top_clientes", {"limit": 5}, "Obtener visión general de clientes"),
        ("obtener_ventas", {"periodo_dias": 30}, "Revisar actividad comercial"),
        ("analizar_tickets", {}, "Revisar incidencias activas"),
        ("__generate_report__", {}, "Generar resumen ejecutivo"),
    ]


@app.route("/api/agent/run", methods=["POST"])
def api_agent_run():
    data = request.get_json(force=True)
    mision = data.get("mision", "")
    memoria = {}
    eventos = []

    eventos.append({"tipo": "mision", "texto": mision, "t": datetime.now().strftime("%H:%M:%S")})

    plan = _agent_plan(mision)
    eventos.append({
        "tipo": "plan",
        "texto": f"He generado un plan de {len(plan)} pasos.",
        "pasos": [p[2] for p in plan],
        "t": datetime.now().strftime("%H:%M:%S"),
    })

    for i, (tool, args, descripcion) in enumerate(plan, 1):
        eventos.append({
            "tipo": "pensamiento",
            "texto": f"Paso {i}: {descripcion}. Voy a invocar '{tool}'.",
            "t": datetime.now().strftime("%H:%M:%S"),
        })

        # Tools especiales internas del agente
        if tool == "__analyze_risk__":
            clientes = memoria.get("buscar_clientes", [])
            facturas = memoria.get("consultar_facturas", [])
            ranking = []
            for c in clientes:
                deuda = sum(f["importe"] for f in facturas if f["cliente"] == c["nombre"])
                count = sum(1 for f in facturas if f["cliente"] == c["nombre"])
                ranking.append({
                    "cliente": c["nombre"],
                    "sector": c["sector"],
                    "facturas_vencidas": count,
                    "deuda_total": round(deuda, 2),
                    "valor_anual": c["valor_anual"],
                    "riesgo": "ALTO" if deuda > 5000 else ("MEDIO" if deuda > 1000 else "BAJO"),
                })
            ranking.sort(key=lambda x: x["deuda_total"], reverse=True)
            memoria["analisis_riesgo"] = ranking
            eventos.append({
                "tipo": "observacion",
                "texto": f"Analizados {len(ranking)} clientes. {sum(1 for r in ranking if r['riesgo']=='ALTO')} con riesgo ALTO.",
                "datos": ranking,
                "t": datetime.now().strftime("%H:%M:%S"),
            })
            continue

        if tool == "__analyze_sales__":
            ventas = memoria.get("obtener_ventas", {})
            top = memoria.get("top_clientes", [])
            total = ventas.get("total", 0) if isinstance(ventas, dict) else 0
            n = len(ventas.get("ventas", [])) if isinstance(ventas, dict) else 0
            media = round(total / n, 2) if n else 0
            memoria["analisis_ventas"] = {
                "total": total, "operaciones": n, "ticket_medio": media, "top_clientes": top,
            }
            eventos.append({
                "tipo": "observacion",
                "texto": f"{n} operaciones, total {total}€, ticket medio {media}€.",
                "datos": memoria["analisis_ventas"],
                "t": datetime.now().strftime("%H:%M:%S"),
            })
            continue

        if tool == "__prioritize__":
            tickets = memoria.get("analizar_tickets", {}).get("tickets", [])
            orden = sorted(tickets, key=lambda x: (
                0 if x["prioridad"] == "alta" else 1 if x["prioridad"] == "media" else 2,
                x["estado"] != "abierto",
            ))
            memoria["tickets_priorizados"] = orden
            eventos.append({
                "tipo": "observacion",
                "texto": f"Tickets priorizados. {sum(1 for t in orden if t['prioridad']=='alta')} de prioridad alta.",
                "datos": orden,
                "t": datetime.now().strftime("%H:%M:%S"),
            })
            continue

        if tool == "__generate_report__":
            contexto = json.dumps(memoria, ensure_ascii=False, indent=2)[:1800]
            sys = ("Eres un analista senior. Redacta un INFORME EJECUTIVO breve y"
                   " profesional en español (120-180 palabras) basado en los datos"
                   " del contexto. Estructura: situación, hallazgos clave, recomendaciones.")
            text_inf, ms, ok_inf = ollama_generate(
                f"Misión: '{mision}'. Datos:\n{contexto}\n\nRedacta el informe.",
                system=sys, temperature=0.35, max_tokens=320, num_ctx=3072, timeout=35,
            )
            if ok_inf:
                informe, src = text_inf, "ollama"
            else:
                informe = _fallback_response(mision, contexto)
                src = "fallback"
            eventos.append({
                "tipo": "resultado",
                "texto": informe,
                "fuente": src,
                "ms": ms,
                "t": datetime.now().strftime("%H:%M:%S"),
            })
            continue

        # Tool MCP real
        try:
            resultado = TOOLS[tool]["fn"](**args)
        except TypeError:
            resultado = TOOLS[tool]["fn"](args) if args else TOOLS[tool]["fn"]()
        except Exception as e:
            # Reintento simulado
            eventos.append({
                "tipo": "error",
                "texto": f"Error en '{tool}': {e}. Reintentando con argumentos por defecto.",
                "t": datetime.now().strftime("%H:%M:%S"),
            })
            try:
                resultado = TOOLS[tool]["fn"]()
            except Exception:
                resultado = []
        memoria[tool] = resultado
        muestra = json.dumps(resultado, ensure_ascii=False)[:240] + "..."
        eventos.append({
            "tipo": "accion",
            "texto": f"Ejecutado '{tool}'. Datos recibidos.",
            "datos_muestra": muestra,
            "t": datetime.now().strftime("%H:%M:%S"),
        })

    eventos.append({
        "tipo": "fin",
        "texto": "Mision completada.",
        "t": datetime.now().strftime("%H:%M:%S"),
    })

    return jsonify({"eventos": eventos, "memoria_final_keys": list(memoria.keys())})


# ----------------------------------------------------------------------
# API - Estado del sistema (badge global)
# ----------------------------------------------------------------------
@app.route("/api/status")
def api_status():
    return jsonify({
        "ollama": ollama_available(),
        "modelos_instalados": ollama_list_models(),
        "modelo_por_defecto": DEFAULT_MODEL,
        "training_index": TRAINING_INDEX.trained,
        "docs_indexados": TRAINING_INDEX.N,
    })


# ----------------------------------------------------------------------
# Main
# ----------------------------------------------------------------------
if __name__ == "__main__":
    init_db()
    detect_best_model()  # Auto-ajusta DEFAULT_MODEL al primer modelo realmente disponible
    print("=" * 60)
    print(" NeuralOps - Mini-SaaS IA - Servidor iniciado")
    print(f" Ollama disponible: {ollama_available()}")
    print(f" Modelos instalados: {ollama_list_models()}")
    print(f" Modelo por defecto: {DEFAULT_MODEL}")
    print(" Abre en el navegador: http://localhost:5050")
    print("=" * 60)
    app.run(host="0.0.0.0", port=5050, debug=True)
