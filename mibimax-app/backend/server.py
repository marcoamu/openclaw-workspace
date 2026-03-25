# Backend server - MiBimax
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
import psycopg2
import json

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_db():
    return psycopg2.connect(host="localhost", port=5432, user="postgres", password="postgres", database="knowledge_base")

# IDEAS
@app.get("/api/ideas")
def get_ideas(sort: str = "newest", limit: int = 50):
    conn = get_db()
    cur = conn.cursor()
    query = "SELECT id, titulo, descripcion, categoria, tags, rating, fuente FROM ai_ideas"
    if sort == "newest": query += " ORDER BY id DESC"
    elif sort == "rating": query += " ORDER BY rating DESC"
    query += f" LIMIT {limit}"
    cur.execute(query)
    ideas = cur.fetchall()
    cur.close()
    conn.close()
    return [{"id": i[0], "titulo": i[1], "descripcion": i[2], "categoria": i[3], "tags": i[4], "rating": i[5], "fuente": i[6]} for i in ideas]

@app.get("/api/ideas/stats")
def get_ideas_stats():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM ai_ideas")
    total = cur.fetchone()[0]
    cur.execute("SELECT categoria, COUNT(*) FROM ai_ideas GROUP BY categoria")
    cats = {c[0]: c[1] for c in cur.fetchall()}
    cur.close()
    conn.close()
    return {"total": total, "by_category": cats}

@app.get("/api/ideas/categories")
def get_ideas_categories():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT DISTINCT categoria FROM ai_ideas")
    cats = [c[0] for c in cur.fetchall()]
    cur.close()
    conn.close()
    return cats

@app.get("/api/prompts")
def get_prompts():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT id, idea_inicial, prompt_mejorado, modelo FROM prompt_enhancements ORDER BY id DESC")
    prompts = cur.fetchall()
    cur.close()
    conn.close()
    return [{"id": p[0], "idea_inicial": p[1], "prompt_mejorado": p[2], "modelo": p[3]} for p in prompts]

@app.get("/api/models")
def get_models():
    return [{"id": "zimage", "name": "ZImage", "category": "image"}, {"id": "sd", "name": "Stable Diffusion", "category": "image"}, {"id": "dalle", "name": "DALL-E", "category": "image"}, {"id": "midjourney", "name": "Midjourney", "category": "image"}]

@app.get("/api/creators/tiktok")
def get_tiktok_creators():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        SELECT username, display_name, categoria, puntuacion, url FROM tiktok_creators 
        WHERE activo = true AND username IS NOT NULL AND username != '' AND puntuacion > 0
        ORDER BY puntuacion DESC
    """)
    creators = cur.fetchall()
    cur.close()
    conn.close()
    return [{"name": c[0], "display": c[1], "categoria": c[2], "score": c[3], "url": c[4]} for c in creators]

@app.get("/api/creators/youtube")
def get_youtube_creators():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        SELECT username, channel_name, categoria, evaluacion, subscribers, temas, mejor_video_titulo, url, foto_url, descripcion 
        FROM youtube_creators WHERE activo = true ORDER BY evaluacion DESC
    """)
    creators = cur.fetchall()
    cur.close()
    conn.close()
    return [{"name": c[1], "display": c[1], "categoria": c[2], "score": c[3], "subscribers": c[4], 
             "temas": c[5], "best_video": c[6], "url": c[7], "foto": c[8], "descripcion": c[9]} for c in creators]

@app.get("/api/news")
def get_news(limit: int = 50):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT id, title, summary, source, url, category, published_date, scraped_at FROM news ORDER BY published_date DESC LIMIT %s", (limit,))
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return [{"id": r[0], "title": r[1], "summary": r[2], "source": r[3], "url": r[4], "category": r[5], "published_date": str(r[6]), "scraped_at": str(r[7]) if r[7] else None} for r in rows]

@app.get("/api/youtube/search")
def youtube_search(q: str):
    return {"results": []}

@app.post("/api/research/search")
def research_search(data: dict):
    return {"results": [], "status": "not_implemented"}

@app.get("/api/calendar/birthdays")
def get_birthdays():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT name, date FROM birthdays")
    bdays = cur.fetchall()
    cur.close()
    conn.close()
    return [{"name": b[0], "date": str(b[1])} for b in bdays]

# FINANCE - Fixed field names to match frontend
@app.get("/api/finanzas/stats")
def get_finance_stats():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT COALESCE(SUM(monto), 0) FROM transacciones WHERE tipo = 'ingreso'")
    income = float(cur.fetchone()[0] or 0)
    cur.execute("SELECT COALESCE(SUM(monto), 0) FROM transacciones WHERE tipo = 'egreso'")
    expense = float(cur.fetchone()[0] or 0)
    cur.close()
    conn.close()
    return {"ingresos": income, "gastos": expense}

@app.get("/api/finanzas/summary")
def get_finance_summary():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT COALESCE(SUM(monto), 0) FROM transacciones WHERE tipo = 'ingreso'")
    income = float(cur.fetchone()[0] or 0)
    cur.execute("SELECT COALESCE(SUM(monto), 0) FROM transacciones WHERE tipo = 'egreso'")
    expense = float(cur.fetchone()[0] or 0)
    cur.close()
    conn.close()
    return {"ingresos": income, "gastos": expense, "balance": income - expense}

@app.get("/api/finanzas/transacciones")
def get_transacciones(year: int = 2026, month: int = None, limit: int = 100):
    conn = get_db()
    cur = conn.cursor()
    if month:
        cur.execute("SELECT id, fecha, descripcion, monto, tipo, categoria FROM transacciones WHERE EXTRACT(YEAR FROM fecha) = %s AND EXTRACT(MONTH FROM fecha) = %s ORDER BY fecha DESC LIMIT %s", (year, month, limit))
    else:
        cur.execute("SELECT id, fecha, descripcion, monto, tipo, categoria FROM transacciones WHERE EXTRACT(YEAR FROM fecha) = %s ORDER BY fecha DESC LIMIT %s", (year, limit))
    trans = cur.fetchall()
    cur.close()
    conn.close()
    # Return with field names frontend expects: anio, mes, fecha, monto
    return [{"id": t[0], "anio": t[1].year if t[1] else None, "mes": t[1].month if t[1] else None, "fecha": str(t[1]) if t[1] else None, "descripcion": t[2], "monto": float(t[3]), "tipo": t[4], "categoria": t[5]} for t in trans]

@app.get("/api/finanzas/periodos")
def get_periodos():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT DISTINCT EXTRACT(YEAR FROM fecha) as anio FROM transacciones ORDER BY anio DESC")
    periods = [{"anio": int(p[0])} for p in cur.fetchall()]
    cur.close()
    conn.close()
    return periods

@app.get("/api/finanzas/categorias")
def get_categorias():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT id, nombre, color, icono FROM categorias ORDER BY nombre")
    cats = [{"id": c[0], "nombre": c[1], "color": c[2], "icono": c[3], "tipo": "egreso"} for c in cur.fetchall()]
    cur.close()
    conn.close()
    return cats

@app.get("/api/finanzas/transacciones-sin-cat")
def get_sin_cat():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT id, fecha, descripcion, monto, tipo FROM transacciones WHERE categoria IS NULL OR categoria = '' ORDER BY fecha DESC")
    trans = cur.fetchall()
    cur.close()
    conn.close()
    return [{"id": t[0], "anio": t[1].year if t[1] else None, "mes": t[1].month if t[1] else None, "fecha": str(t[1]) if t[1] else None, "descripcion": t[2], "monto": float(t[3]), "tipo": t[4]} for t in trans]

@app.post("/api/ideas/generate")
def generate_ideas(data: dict):
    return {"generated": 0, "ideas": []}

@app.post("/api/prompts/enhance")
def enhance_prompt(data: dict):
    idea = data.get("idea", "")
    return {"prompt": f"{idea}, highly detailed, 8k", "modelo": data.get("modelo", "zimage")}

@app.post("/api/prompts")
def create_prompt(data: dict):
    return {"id": 1}

@app.post("/api/creators/tiktok")
def create_tiktok_creator(data: dict):
    return {"success": True}

@app.get("/api/videos")
def get_videos():
    return []

@app.get("/api/videos/list")
def list_videos():
    import os
    video_dir = "/root/.openclaw/workspace/mibimax-app/frontend/public/videos"
    videos = []
    if os.path.exists(video_dir):
        for f in os.listdir(video_dir):
            if f.endswith(('.mp4', '.webm')):
                videos.append({"name": f, "url": f"/videos/{f}"})
    return videos

@app.get("/api/podcast")
def get_podcasts():
    return []

@app.get("/api/newsletter")
def get_newsletters():
    return []

@app.get("/api/settings")
def get_settings():
    return {"theme": "dark", "language": "es", "notifications": True}

@app.put("/api/settings")
def update_settings(data: dict):
    return {"success": True}

# ==================== CREATORS - Additional endpoints ====================

@app.get("/api/creators/linkedin")
def get_linkedin_creators():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        SELECT username, display_name, titulo, empresa, seguidores, categoria, foto_url, descripcion, url
        FROM linkedin_creators WHERE activo = true ORDER BY puntuacion DESC
    """)
    creators = cur.fetchall()
    cur.close()
    conn.close()
    return [{"name": c[0], "display": c[1], "titulo": c[2], "empresa": c[3], 
             "seguidores": c[4], "categoria": c[5], "foto": c[6], "descripcion": c[7], "url": c[8]} for c in creators]

@app.post("/api/creators/extraer-reglas")
def extraer_reglas():
    return {"status": "ok", "message": "Rules extraction not implemented"}

@app.post("/api/creators/{platform}/extraer-videos")
def extraer_videos(platform: str, username: str):
    return {"status": "ok", "videos": [], "message": f"Video extraction for {platform}/{username} not implemented"}

@app.post("/api/creators/{platform}/actualizar")
def actualizar_creador(platform: str, username: str):
    return {"status": "ok", "message": f"Update for {platform}/{username} not implemented"}

# ==================== KANBAN ====================

@app.get("/api/kanban/tasks")
def get_kanban_tasks():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT id, title, description, status, priority, agent, created_at FROM kanban_tasks ORDER BY created_at DESC")
    tasks = cur.fetchall()
    cur.close()
    conn.close()
    return [{"id": t[0], "titulo": t[1], "descripcion": t[2], "status": t[3], "prioridad": t[4], 
             "agent": t[5], "created_at": str(t[6])} for t in tasks]

@app.post("/api/kanban/tasks")
def create_kanban_task(data: dict):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO kanban_tasks (title, description, status, priority, agent)
        VALUES (%s, %s, %s, %s, %s)
        RETURNING id
    """, (data.get("titulo"), data.get("descripcion"), data.get("status", "todo"), 
          data.get("prioridad", "medium"), data.get("agent")))
    new_id = cur.fetchone()[0]
    conn.commit()
    cur.close()
    conn.close()
    return {"id": new_id}

@app.put("/api/kanban/tasks/{task_id}")
def update_kanban_task(task_id: int, data: dict):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        UPDATE kanban_tasks SET title=%s, description=%s, status=%s, priority=%s, agent=%s
        WHERE id=%s
    """, (data.get("titulo"), data.get("descripcion"), data.get("status"), 
          data.get("prioridad"), data.get("agent"), task_id))
    conn.commit()
    cur.close()
    conn.close()
    return {"success": True}

@app.delete("/api/kanban/tasks/{task_id}")
def delete_kanban_task(task_id: int):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM kanban_tasks WHERE id = %s", (task_id,))
    conn.commit()
    cur.close()
    conn.close()
    return {"success": True}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
