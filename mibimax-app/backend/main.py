"""
MiMultiMax Backend - FastAPI
Usa el venv de LangGraph en /root/.openclaw/workspace/venv_langgraph
"""

import sys
import os

# Add venv to path
VENV_PATH = "/root/.openclaw/workspace/venv_langgraph/lib/python3.12/site-packages"
if VENV_PATH not in sys.path:
    sys.path.insert(0, VENV_PATH)

# Add project to path  
sys.path.insert(0, '/root/.openclaw/workspace/agents/mibimax')

from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
import psycopg2

app = FastAPI(title="MiMultiMax API", version="2.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DB_URL = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/knowledge_base")

def get_db():
    return psycopg2.connect(DB_URL)

# Routes
@app.get("/")
def root():
    return {"message": "MiMultiMax API v2.0", "status": "online", "langgraph": True}

@app.get("/health")
def health():
    return {"status": "healthy", "backend": "fastapi", "langgraph": "enabled", "port": 8000}

# Agent endpoint with real LangGraph
@app.post("/api/agents/run")
def run_agent(task: dict):
    from orchestrator import run_task
    result = run_task(task.get("task", ""), task.get("session_id", "default"))
    return result

@app.get("/api/agents")
def list_agents():
    return {
        "researcher": {"role": "Investigador", "description": "Investiga y analiza"},
        "coder": {"role": "Programador", "description": "Genera código"},
        "finance": {"role": "Analista Financiero", "description": "Analiza finanzas"},
        "content": {"role": "Gestor de Contenido", "description": "Gestiona contenido"},
        "writer": {"role": "Redactor", "description": "Escribe y resume"}
    }

@app.get("/api/memory/{session_id}")
def get_memory(session_id: str):
    from orchestrator import get_session_memory
    return get_session_memory(session_id)

# Finance
@app.get("/api/finanzas/summary")
def finanzas_summary():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        SELECT 
            COALESCE(SUM(CASE WHEN tipo = 'ingreso' THEN importe ELSE 0 END), 0) as ingresos,
            COALESCE(SUM(CASE WHEN tipo = 'gasto' THEN ABS(importe) ELSE 0 END), 0) as gastos
        FROM transacciones
    """)
    row = cur.fetchone()
    cur.close()
    conn.close()
    return {"ingresos": row[0] or 0, "gastos": row[1] or 0, "balance": (row[0] or 0) - (row[1] or 0)}

@app.get("/api/finanzas/transacciones")
def transacciones(limit: int = 50):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT fecha, descripcion, importe, tipo FROM transacciones ORDER BY fecha DESC LIMIT %s", (limit,))
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return [{"fecha": str(r[0]), "descripcion": r[1], "importe": float(r[2]), "tipo": r[3]} for r in rows]

# Content
@app.get("/api/content")
def get_content():
    conn = get_db()
    cur = conn.cursor()
    
    cur.execute("SELECT id, titulo, creador, fecha_extraccion FROM content_tracking ORDER BY fecha_extraccion DESC LIMIT 20")
    tiktok = [{"id": str(r[0]), "titulo": r[1], "creador": r[2], "fecha": str(r[3]), "plataforma": "tiktok"} for r in cur.fetchall()]
    
    cur.execute("SELECT id, titulo, creador, fecha_extraccion FROM content_tracking_yt ORDER BY fecha_extraccion DESC LIMIT 20")
    youtube = [{"id": str(r[0]), "titulo": r[1], "creador": r[2], "fecha": str(r[3]), "plataforma": "youtube"} for r in cur.fetchall()]
    
    cur.close()
    conn.close()
    return {"tiktok": tiktok, "youtube": youtube}

# Creators
@app.get("/api/creators/tiktok")
def get_tiktok_creators():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT username, display_name, followers, puntuacion FROM tiktok_creators ORDER BY puntuacion DESC LIMIT 50")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return [{"name": r[0], "display": r[1], "followers": r[2], "score": r[3]} for r in rows]

@app.get("/api/creators/youtube")
def get_youtube_creators():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT channel_name, subscribers, puntuacion FROM youtube_creators ORDER BY puntuacion DESC LIMIT 50")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return [{"name": r[0], "followers": r[1], "score": r[2]} for r in rows]

@app.get("/api/creators/linkedin")
def get_linkedin_creators():
    conn = get_db()
    cur = conn.cursor()
    try:
        cur.execute("SELECT username, display_name, seguidores, categoria, puntuacion FROM linkedin_creators ORDER BY puntuacion DESC LIMIT 50")
        rows = cur.fetchall()
        return [{"name": r[0], "display": r[1], "followers": r[2], "categoria": r[3], "score": r[4]} for r in rows]
    except:
        return []
    finally:
        cur.close()
        conn.close()

# Analytics
@app.get("/api/analytics")
def get_analytics():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM transacciones"); tx = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM tiktok_creators"); tt = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM youtube_creators"); yt = cur.fetchone()[0]
    cur.close()
    conn.close()
    return {"transacciones": tx, "tiktok_creators": tt, "youtube_creators": yt}

@app.get("/api/system/status")
def system_status():
    return {
        "backend": "fastapi",
        "version": "2.0.0",
        "langgraph": True,
        "venv": "/root/.openclaw/workspace/venv_langgraph"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)


# CRUD Endpoints for Creators
class Creator(BaseModel):
    platform: str
    username: str
    display: str = ""
    url: str = ""
    categoria: str = "General"
    puntuacion: int = 5
    followers: int = 0

@app.post("/api/creators/tiktok")
def add_tiktok(c: Creator):
    conn = get_db()
    cur = conn.cursor()
    try:
        cur.execute("""
            INSERT INTO tiktok_creators (username, display_name, followers, categoria, puntuacion, foto_url, activo, fecha_alta)
            VALUES (%s, %s, %s, %s, %s, %s, true, NOW())
            ON CONFLICT (username) DO UPDATE SET puntuacion = EXCLUDED.puntuacion
            RETURNING username
        """, (c.username, c.display, c.followers, c.categoria, c.puntuacion, c.url))
        conn.commit()
        return {"success": True}
    except Exception as e:
        return {"error": str(e)}
    finally:
        cur.close()
        conn.close()

@app.delete("/api/creators/tiktok/{username}")
def delete_tiktok(username: str):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM tiktok_creators WHERE username = %s", (username,))
    conn.commit()
    cur.close()
    conn.close()
    return {"success": True}

@app.post("/api/creators/youtube")
def add_youtube(c: Creator):
    conn = get_db()
    cur = conn.cursor()
    try:
        cur.execute("""
            INSERT INTO youtube_creators (channel_name, foto_url, subscribers, categoria, puntuacion, activo, fecha_alta)
            VALUES (%s, %s, %s, %s, %s, true, NOW())
            ON CONFLICT (channel_name) DO UPDATE SET puntuacion = EXCLUDED.puntuacion
            RETURNING channel_name
        """, (c.username, c.url, c.followers, c.categoria, c.puntuacion))
        conn.commit()
        return {"success": True}
    except Exception as e:
        return {"error": str(e)}
    finally:
        cur.close()
        conn.close()

@app.delete("/api/creators/youtube/{username}")
def delete_youtube(username: str):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM youtube_creators WHERE channel_name = %s", (username,))
    conn.commit()
    cur.close()
    conn.close()
    return {"success": True}

@app.post("/api/creators/linkedin")
def add_linkedin(c: Creator):
    conn = get_db()
    cur = conn.cursor()
    try:
        cur.execute("""
            INSERT INTO linkedin_creators (username, display_name, seguidores, categoria, puntuacion, foto_url, activo, fecha_alta)
            VALUES (%s, %s, %s, %s, %s, %s, true, NOW())
            ON CONFLICT (username) DO UPDATE SET puntuacion = EXCLUDED.puntuacion
            RETURNING username
        """, (c.username, c.display, c.followers, c.categoria, c.puntuacion, c.url))
        conn.commit()
        return {"success": True}
    except Exception as e:
        return {"error": str(e)}
    finally:
        cur.close()
        conn.close()

@app.delete("/api/creators/linkedin/{username}")
def delete_linkedin(username: str):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM linkedin_creators WHERE username = %s", (username,))
    conn.commit()
    cur.close()
    conn.close()
    return {"success": True}
