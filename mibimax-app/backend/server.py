# Backend server - MiBimax
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
import psycopg2
import json

# Redis cachefrom datetime import datetime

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


# ==================== MINIMAX API ====================

import os

def enhance_with_minimax(idea, estilo="cinematic"):
    """Use MiniMax M2.7 to enhance prompts intelligently"""
    try:
        api_key = os.environ.get("MINIMAX_API_KEY", "")
        if not api_key:
            # Fallback to local enhancement
            return local_enhance(idea, estilo)
        
        import urllib.request
        import urllib.error
        
        # Enhancement prompts for different styles
        style_prompts = {
            "cinematic": "You are an expert cinematographer and visual artist. Enhance this concept into a stunning cinematic prompt with dramatic lighting, volumetric effects, and epic composition.",
            "photorealistic": "You are a professional photographer. Enhance this concept into a photorealistic prompt with perfect lighting, sharp focus, and realistic textures.",
            "fantasy": "You are a fantasy art master. Enhance this concept into an epic fantasy prompt with mystical atmosphere, magical elements, and detailed creatures.",
            "anime": "You are an anime artist. Enhance this concept into a vibrant anime prompt with clean lines, detailed backgrounds, and dynamic composition.",
            "digital-art": "You are a digital art virtuoso. Enhance this concept into a digital art prompt with concept art quality and artstation style.",
            "concept-art": "You are a Hollywood concept artist. Enhance this concept into a production-quality concept art prompt with cinematic framing and detailed design."
        }
        
        system_prompt = style_prompts.get(estilo, style_prompts["cinematic"])
        
        payload = {
            "model": "MiniMax-M2.7",
            "messages": [
                {"role": "system", "content": system_prompt + " Only respond with the enhanced prompt, nothing else. Make it detailed and visually descriptive."},
                {"role": "user", "content": f"Enhance this concept: {idea}"}
            ],
            "max_tokens": 500,
            "temperature": 0.8
        }
        
        req = urllib.request.Request(
            "https://api.minimax.io/anthropic/v1/messages",
            data=json.dumps(payload).encode(),
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
                "anthropic-version": "2023-06-01"
            },
            method="POST"
        )
        
        with urllib.request.urlopen(req, timeout=30) as response:
            result = json.loads(response.read().decode())
            return result["content"][0]["text"].strip()
    
    except Exception as e:
        print(f"MiniMax error: {e}")
        return local_enhance(idea, estilo)

def local_enhance(idea, estilo):
    """Local enhancement when API is not available"""
    enhancements = {
        "cinematic": f"{idea}, cinematic lighting, dramatic shadows, volumetric fog, bokeh effect, shallow depth of field, 8k ultra HD, photorealistic, wide angle lens, epic cinematic composition, movie still",
        "photorealistic": f"{idea}, professional photography, hyper-detailed, 8k resolution, sharp focus, realistic textures, natural lighting, studio quality, photorealistic render, sharp details",
        "fantasy": f"{idea}, fantasy art, epic composition, mystical atmosphere, magical lighting, detailed fantasy creatures, masterpiece quality, dark fantasy aesthetic, ethereal glow, intricate details",
        "anime": f"{idea}, anime style artwork, vibrant colors, clean lineart, detailed anime background, cinematic anime composition, Japanese animation style, Studio Ghibli inspired, beautiful anime scenery",
        "digital-art": f"{idea}, digital painting, concept art style, highly detailed illustration, Artstation trending, masterpiece, digital art, professional quality, detailed environment",
        "concept-art": f"{idea}, concept art, pre-visualization, production design, detailed, cinematic lighting, film concept art, Hollywood quality, matte painting style, architectural details"
    }
    return enhancements.get(estilo, enhancements["cinematic"])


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
def get_finance_summary(year: str = ""):
    conn = get_db()
    cur = conn.cursor()
    
    # Handle "all" or empty year - return all-time totals
    if not year or year == "all":
        cur.execute("SELECT COALESCE(SUM(monto), 0) FROM transacciones WHERE tipo = 'ingreso'")
        income = float(cur.fetchone()[0] or 0)
        cur.execute("SELECT COALESCE(SUM(monto), 0) FROM transacciones WHERE tipo = 'egreso'")
        expense = float(cur.fetchone()[0] or 0)
        
        # Get totals by category for all time
        cur.execute("""
            SELECT categoria, 
            COALESCE(SUM(CASE WHEN tipo = 'ingreso' THEN monto ELSE 0 END), 0) - 
            COALESCE(SUM(CASE WHEN tipo = 'egreso' THEN ABS(monto) ELSE 0 END), 0) as total
            FROM transacciones 
            WHERE categoria IS NOT NULL AND categoria != ''
            GROUP BY categoria 
            ORDER BY total DESC
        """)
        by_category = [{"categoria": c[0], "total": float(c[1])} for c in cur.fetchall()]
    else:
        year_int = int(year)
        year_filter = f"AND EXTRACT(YEAR FROM fecha) = {year_int}"
        cur.execute(f"SELECT COALESCE(SUM(monto), 0) FROM transacciones WHERE tipo = 'ingreso' {year_filter}")
        income = float(cur.fetchone()[0] or 0)
        cur.execute(f"SELECT COALESCE(SUM(monto), 0) FROM transacciones WHERE tipo = 'egreso' {year_filter}")
        expense = float(cur.fetchone()[0] or 0)
        
        cur.execute(f"""
            SELECT categoria, 
            COALESCE(SUM(CASE WHEN tipo = 'ingreso' THEN monto ELSE 0 END), 0) -
            COALESCE(SUM(CASE WHEN tipo = 'egreso' THEN ABS(monto) ELSE 0 END), 0) as total
            FROM transacciones 
            WHERE categoria IS NOT NULL AND categoria != '' {year_filter}
            GROUP BY categoria 
            ORDER BY total DESC
        """)
        by_category = [{"categoria": c[0], "total": float(c[1])} for c in cur.fetchall()]
    
    cur.close()
    conn.close()
    return {"ingresos": income, "gastos": expense, "balance": income - expense, "por_categoria": by_category}

@app.get("/api/finanzas/transacciones")
def get_transacciones(year: str = "2026", month: int = None, limit: int = 100):
    conn = get_db()
    cur = conn.cursor()
    
    # Handle "all" or empty year - return all transactions
    if not year or year == "all":
        if month:
            cur.execute("SELECT id, fecha, descripcion, monto, tipo, categoria FROM transacciones WHERE EXTRACT(MONTH FROM fecha) = %s ORDER BY fecha DESC LIMIT %s", (month, limit))
        else:
            cur.execute("SELECT id, fecha, descripcion, monto, tipo, categoria FROM transacciones ORDER BY fecha DESC LIMIT %s", (limit,))
    else:
        year_int = int(year)
        if month:
            cur.execute("SELECT id, fecha, descripcion, monto, tipo, categoria FROM transacciones WHERE EXTRACT(YEAR FROM fecha) = %s AND EXTRACT(MONTH FROM fecha) = %s ORDER BY fecha DESC LIMIT %s", (year_int, month, limit))
        else:
            cur.execute("SELECT id, fecha, descripcion, monto, tipo, categoria FROM transacciones WHERE EXTRACT(YEAR FROM fecha) = %s ORDER BY fecha DESC LIMIT %s", (year_int, limit))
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

@app.post("/api/finanzas/categorias")
def create_categoria(data: dict):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO categorias (nombre, color, icono)
        VALUES (%s, %s, %s)
        RETURNING id
    """, (data.get("nombre"), data.get("color", "#6366f1"), data.get("icono", "📁")))
    new_id = cur.fetchone()[0]
    conn.commit()
    cur.close()
    conn.close()
    return {"id": new_id, "nombre": data.get("nombre")}

@app.post("/api/finanzas/categorias")
def create_categoria(data: dict):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO categorias (nombre, color, icono)
        VALUES (%s, %s, %s)
        RETURNING id
    """, (data.get("nombre", ""), data.get("color", "#6366f1"), data.get("icono", "📁")))
    new_id = cur.fetchone()[0]
    conn.commit()
    cur.close()
    conn.close()
    return {"id": new_id, "nombre": data.get("nombre")}

@app.get("/api/finanzas/categorias")
def get_categorias():
    conn = get_db()
    cur = conn.cursor()
    # First get categories from categorias table
    cur.execute("SELECT id, nombre, color, icono FROM categorias ORDER BY nombre")
    cats = [{"id": c[0], "nombre": c[1], "color": c[2], "icono": c[3], "tipo": "egreso"} for c in cur.fetchall()]
    
    # Get unique categories from transacciones
    cur.execute("SELECT DISTINCT categoria FROM transacciones WHERE categoria IS NOT NULL AND categoria != ''")
    trans_cats = [c[0] for c in cur.fetchall()]
    
    # Add any missing categories from transacciones
    existing_names = [c["nombre"] for c in cats]
    for i, cat in enumerate(trans_cats):
        if cat not in existing_names:
            cats.append({"id": 100+i, "nombre": cat, "color": "#888888", "icono": "📁", "tipo": "egreso"})
    
    cur.close()
    conn.close()
    return cats

@app.get("/api/finanzas/transacciones-sin-cat")
def get_sin_cat(year: int = None, limit: int = 1000):
    conn = get_db()
    cur = conn.cursor()
    year_filter = f"AND EXTRACT(YEAR FROM fecha) = {year}" if year else ""
    cur.execute(f"""
        SELECT id, fecha, descripcion, monto, tipo, categoria 
        FROM transacciones 
        WHERE (categoria IS NULL OR categoria = '' OR categoria = 'Otros')
        {year_filter}
        ORDER BY fecha DESC 
        LIMIT {limit}
    """)
    trans = cur.fetchall()
    cur.close()
    conn.close()
    return [{"id": t[0], "anio": t[1].year if t[1] else None, "mes": t[1].month if t[1] else None, "fecha": str(t[1]) if t[1] else None, "descripcion": t[2], "monto": float(t[3]), "tipo": t[4], "categoria": t[5]} for t in trans]

@app.post("/api/ideas/generate")
def generate_ideas(data: dict):
    return {"generated": 0, "ideas": []}

@app.post("/api/prompts/enhance")
def enhance_prompt(data: dict):
    idea = data.get("idea", "")
    estilo = data.get("estilo", "cinematic")
    modelo = data.get("modelo", "minimax")
    
    if modelo == "minimax" or modelo == "MiniMax-M2.7":
        enhanced = enhance_with_minimax(idea, estilo)
    else:
        enhanced = local_enhance(idea, estilo)
    
    return {"prompt": enhanced, "modelo": modelo}

@app.post("/api/prompts")
def create_prompt(data: dict):
    """Create a new prompt in the database"""
    conn = get_db()
    cur = conn.cursor()
    try:
        cur.execute("""
            INSERT INTO prompt_enhancements (idea_inicial, prompt_mejorado, modelo, categoria, pautas)
            VALUES (%s, %s, %s, %s, %s)
            RETURNING id
        """, (
            data.get("idea_inicial", ""),
            data.get("prompt_mejorado", ""),
            data.get("modelo", ""),
            data.get("categoria", "general"),
            data.get("pautas", "")
        ))
        new_id = cur.fetchone()[0]
        conn.commit()
        cur.close()
        conn.close()
        return {"id": new_id, "success": True}
    except Exception as e:
        conn.rollback()
        cur.close()
        conn.close()
        return {"error": str(e)}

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
    """Scrape creator info from the platform"""
    conn = get_db()
    cur = conn.cursor()
    
    if platform == "tiktok":
        cur.execute("""
            SELECT username, display_name, categoria, puntuacion, url FROM tiktok_creators 
            WHERE username = %s
        """, (username,))
    elif platform == "youtube":
        cur.execute("""
            SELECT username, channel_name, categoria, evaluacion, subscribers, temas, url 
            FROM youtube_creators WHERE username = %s OR channel_name = %s
        """, (username, username))
    elif platform == "linkedin":
        cur.execute("""
            SELECT username, display_name, titulo, empresa, seguidores, categoria, url
            FROM linkedin_creators WHERE username = %s
        """, (username,))
    
    result = cur.fetchone()
    cur.close()
    conn.close()
    
    if result:
        return {"success": True, "data": {"username": result[0], "name": result[1], "categoria": result[2], "score": result[3], "followers": result[4]}}
    return {"success": False, "error": "Creador no encontrado"}

@app.post("/api/creators/{platform}/actualizar")
def actualizar_creador(platform: str, username: str):
    return {"status": "ok", "message": f"Update for {platform}/{username} not implemented"}

# ==================== KANBAN ====================

@app.get("/api/kanban/tasks")
def get_kanban_tasks():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT id, title, description, status, priority, agent, proposal_status, proposal_text, info_requested, info_question, result_text, comments, created_at FROM kanban_tasks ORDER BY created_at DESC")
    tasks = cur.fetchall()
    cur.close()
    conn.close()
    return [{"id": t[0], "titulo": t[1], "title": t[1], "descripcion": t[2], "description": t[2], "status": t[3], "priority": t[4], 
             "agent": t[5], "proposal_status": t[6], "proposal_text": t[7], "info_requested": t[8], 
             "info_question": t[9], "result_text": t[10], "comments": t[11], "created_at": str(t[12])} for t in tasks]

@app.post("/api/kanban/tasks")
def create_kanban_task(data: dict):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO kanban_tasks (title, description, status, priority, agent)
        VALUES (%s, %s, %s, %s, %s)
        RETURNING id
    """, (data.get("title") or data.get("titulo"), data.get("description") or data.get("descripcion"), 
          data.get("status", "backlog"), data.get("priority") or data.get("prioridad", "medium"), 
          data.get("agent", "general")))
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
        UPDATE kanban_tasks SET title=%s, description=%s, status=%s, priority=%s, agent=%s, result_text=%s, comments=%s
        WHERE id=%s
    """, (data.get("title") or data.get("titulo"), data.get("description") or data.get("descripcion"), 
          data.get("status"), data.get("priority") or data.get("prioridad"), data.get("agent"),
          data.get("result_text"), data.get("comments"), task_id))
    conn.commit()
    cur.close()
    conn.close()
    return {"success": True}

@app.delete("/api/kanban/tasks/{task_id}")
def delete_kanban_task(task_id: int):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM kanban_tasks WHERE modelo = %s", (task_id,))
    conn.commit()
    cur.close()
    conn.close()
    return {"success": True}

# ==================== CONTENT ====================

@app.get("/api/content")
def get_content():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        SELECT id, titulo, plataforma, fecha_publicacion, views, likes, video_url, fecha_extraccion
        FROM content_tracking ORDER BY fecha_extraccion DESC LIMIT 100
    """)
    rows = cur.fetchall()
    cur.close()
    conn.close()
    
    # Group by plataforma
    result = {"tiktok": [], "youtube": [], "linkedin": []}
    for r in rows:
        item = {"id": str(r[0]), "titulo": r[1], "plataforma": r[2], "fecha": str(r[3]) if r[3] else None, 
                "vistas": r[4], "likes": r[5], "url": r[6], "created_at": str(r[7]) if r[7] else None}
        platform = r[2].lower() if r[2] else "tiktok"
        if platform in result:
            result[platform].append(item)
        else:
            result["tiktok"].append(item)
    return result

@app.put("/api/content/{content_id}")
def update_content(content_id: str, data: dict):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        UPDATE content_tracking SET titulo=%s, plataforma=%s, views=%s, likes=%s, video_url=%s
        WHERE id=%s
    """, (data.get("titulo"), data.get("plataforma"), data.get("vistas"), 
          data.get("likes"), data.get("url"), content_id))
    conn.commit()
    cur.close()
    conn.close()
    return {"success": True}

@app.delete("/api/content/{content_id}")
def delete_content(content_id: str):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM content_tracking WHERE modelo = %s", (content_id,))
    conn.commit()
    cur.close()
    conn.close()
    return {"success": True}

@app.post("/api/content/{content_id}/transcribe")
def transcribe_content(content_id: str):
    return {"status": "not_implemented", "message": "Transcription not implemented"}


# ==================== LOGIN ====================

@app.post("/api/login")
def login(data: dict):
    username = data.get("username")
    password = data.get("password")
    
    # Simple hardcoded admin check
    if username == "admin" and password == "Control9capo8":
        return {
            "token": "admin-token-123",
            "user": {"username": "admin", "role": "admin"}
        }
    
    return {"detail": "Credenciales inválidas"}, 401

# ==================== CREATORS PUT ====================

@app.put("/api/creators/{platform}/{username}")
def update_creator(platform: str, username: str, data: dict):
    return {"success": True, "message": f"Updated {platform}/{username}"}

# ==================== REGLAS ====================

@app.get("/api/finanzas/reglas")
def get_reglas():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT id, palabra_clave, categoria, created_at FROM categoria_reglas ORDER BY created_at DESC")
    reglas = cur.fetchall()
    cur.close()
    conn.close()
    return [{"id": r[0], "palabra": r[1], "categoria": r[2], "created_at": str(r[3])} for r in reglas]

@app.post("/api/finanzas/reglas")
def create_regla(data: dict):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO categoria_reglas (palabra_clave, categoria)
        VALUES (%s, %s)
        RETURNING id
    """, (data.get("palabra"), data.get("categoria")))
    new_id = cur.fetchone()[0]
    conn.commit()
    cur.close()
    conn.close()
    return {"id": new_id}

@app.delete("/api/finanzas/reglas/{palabra}")
def delete_regla(palabra: str):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM categoria_reglas WHERE palabra_clave = %s", (palabra,))
    conn.commit()
    cur.close()
    conn.close()
    return {"success": True}
    conn = get_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM categoria_reglas WHERE modelo = %s", (regla_id,))
    conn.commit()
    cur.close()
    conn.close()
    return {"success": True}

# ==================== TRANSACCIONES POR CATEGORÍA ====================

@app.get("/api/finanzas/transacciones/categoria/{categoria}")
def get_transacciones_por_categoria(categoria: str, year: int = None, limit: int = 1000):
    conn = get_db()
    cur = conn.cursor()
    year_filter = f"AND EXTRACT(YEAR FROM fecha) = {year}" if year else ""
    
    if categoria == "Otros":
        cur.execute(f"""
            SELECT id, fecha, descripcion, monto, tipo, categoria 
            FROM transacciones 
            WHERE (categoria IS NULL OR categoria = '' OR categoria = 'Otros')
            {year_filter}
            ORDER BY fecha DESC 
            LIMIT %s
        """, (limit,))
    else:
        cur.execute(f"""
            SELECT id, fecha, descripcion, monto, tipo, categoria 
            FROM transacciones 
            WHERE categoria = %s {year_filter}
            ORDER BY fecha DESC 
            LIMIT %s
        """, (categoria, limit))
    trans = cur.fetchall()
    cur.close()
    conn.close()
    return [{"id": t[0], "fecha": str(t[1]), "descripcion": t[2], "monto": float(t[3]), "tipo": t[4], "categoria": t[5]} for t in trans]

# ==================== APLICAR REGLA ====================

@app.post("/api/finanzas/aplicar-regla")
def aplicar_regla(data: dict):
    palabra = data.get("palabra", "").lower()
    categoria = data.get("categoria", "")
    
    conn = get_db()
    cur = conn.cursor()
    
    # Use LIKE for broader matching (case insensitive)
    like_pattern = f'%{palabra}%'
    
    # Find transactions matching the word anywhere in description
    cur.execute("""
        SELECT id, descripcion FROM transacciones 
        WHERE LOWER(descripcion) LIKE %s AND (categoria IS NULL OR categoria = '' OR categoria = 'Otros')
    """, (like_pattern,))
    
    matching = cur.fetchall()
    count = len(matching)
    
    if count > 0:
        # Update them - apply to ALL transactions with that pattern (not just uncategorized)
        cur.execute("""
            UPDATE transacciones 
            SET categoria = %s 
            WHERE LOWER(descripcion) LIKE %s
        """, (categoria, like_pattern))
        conn.commit()
    
    cur.close()
    conn.close()
    
    return {"actualizadas": count, "palabra": palabra, "categoria": categoria}



@app.get("/api/system/status")
def system_status():
    import socket
    services = {}
    for port, name in [(3000, "Frontend"), (8000, "Backend"), (5432, "5432")]:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(1)
        result = sock.connect_ex(('localhost', port))
        services[name] = "OK" if result == 0 else "DOWN"
        sock.close()
    return {"services": services, "timestamp": str(datetime.now())}

# ==================== METRICS DASHBOARD ====================

@app.get("/api/metrics/dashboard")
def metrics_dashboard():
    import subprocess
    conn = get_db()
    cur = conn.cursor()
    
    # Get DB stats
    cur.execute("SELECT COUNT(*) FROM transacciones")
    total_tx = cur.fetchone()[0]
    
    cur.execute("SELECT COUNT(*) FROM transacciones WHERE fecha >= CURRENT_DATE - INTERVAL '30 days'")
    tx_month = cur.fetchone()[0]
    
    cur.execute("SELECT COUNT(*) FROM transacciones WHERE categoria = 'Otros' OR categoria IS NULL OR categoria = ''")
    uncategorized = cur.fetchone()[0]
    
    cur.execute("SELECT COALESCE(SUM(monto), 0) FROM transacciones WHERE tipo = 'ingreso' AND fecha >= CURRENT_DATE - INTERVAL '30 days'")
    income_month = float(cur.fetchone()[0])
    
    cur.execute("SELECT COALESCE(SUM(ABS(monto)), 0) FROM transacciones WHERE tipo = 'egreso' AND fecha >= CURRENT_DATE - INTERVAL '30 days'")
    expense_month = float(cur.fetchone()[0])
    
    # Get BTC price
    cur.execute("SELECT price FROM asset_prices WHERE asset = 'BTC' ORDER BY fetched_at DESC LIMIT 1")
    btc_price = cur.fetchone()[0] if cur.fetchone() else 0
    try:
        cur.execute("SELECT price FROM asset_prices WHERE asset = 'BTC' ORDER BY fetched_at DESC LIMIT 1")
        btc_price = float(cur.fetchone()[0])
    except:
        btc_price = 0
    
    # Get latest ideas count
    cur.execute("SELECT COUNT(*) FROM ideas WHERE created_at >= CURRENT_DATE - INTERVAL '7 days'")
    ideas_week = cur.fetchone()[0]
    
    cur.close()
    conn.close()
    
    # System stats
    try:
        mem_result = subprocess.run(['free', '-h'], capture_output=True, text=True)
        mem_lines = mem_result.stdout.split('\n')
        mem_info = mem_lines[1].split()[2] if len(mem_lines) > 1 else "N/A"
    except:
        mem_info = "N/A"
    
    return {
        "database": {
            "total_transactions": total_tx,
            "transactions_this_month": tx_month,
            "uncategorized": uncategorized,
            "income_this_month": income_month,
            "expense_this_month": expense_month,
            "balance_this_month": income_month - expense_month
        },
        "system": {
            "memory": mem_info,
            "uptime": "OK"
        },
        "content": {
            "ideas_this_week": ideas_week
        },
        "crypto": {
            "btc_price": btc_price
        },
        "services": {
            "frontend": "OK" if ss_check(3000) else "DOWN",
            "backend": "OK" if ss_check(8000) else "DOWN",
            "database": "OK" if db_check() else "DOWN"
        }
    }

def ss_check(port):
    import socket
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(1)
    result = sock.connect_ex(('localhost', port))
    sock.close()
    return result == 0

def db_check():
    try:
        conn = get_db()
        cur = conn.cursor()
        cur.execute("SELECT 1")
        cur.close()
        conn.close()
        return True
    except:
        return False

# ==================== USAGE TRACKING ====================

import os
from datetime import datetime

USAGE_FILE = "/root/.openclaw/workspace/data/usage_stats.json"

def get_usage_stats():
    """Get usage statistics"""
    try:
        if os.path.exists(USAGE_FILE):
            with open(USAGE_FILE, 'r') as f:
                return json.load(f)
    except:
        pass
    return {
        "apiCalls": 0,
        "totalTokens": 0,
        "costEstimate": 0,
        "byService": {
            "Backend API": 0,
            "Frontend": 0,
            "Cron Jobs": 0,
            "Alerts": 0
        },
        "lastReset": datetime.now().isoformat()
    }

@app.get("/api/metrics/usage")
def get_usage():
    """Get usage statistics"""
    stats = get_usage_stats()
    
    # Calculate estimated cost (rough estimate)
    # MiniMax M2.7: ~$0.4 per 1M input tokens, $1.5 per 1M output
    input_cost = stats.get("totalTokens", 0) * 0.4 / 1_000_000
    output_cost = stats.get("totalTokens", 0) * 1.5 / 1_000_000 * 0.3  # Assume 30% output
    stats["costEstimate"] = round(input_cost + output_cost, 4)
    
    # Get daily stats
    today = datetime.now().strftime("%Y-%m-%d")
    daily_key = f"daily_{today}"
    stats["daily"] = stats.get(daily_key, {"calls": 0, "tokens": 0})
    
    return stats

@app.post("/api/metrics/usage/track")
def track_usage(data: dict):
    """Track API usage"""
    stats = get_usage_stats()
    
    # Increment counters
    stats["apiCalls"] = stats.get("apiCalls", 0) + 1
    stats["totalTokens"] = stats.get("totalTokens", 0) + data.get("tokens", 0)
    
    service = data.get("service", "Backend API")
    if service in stats["byService"]:
        stats["byService"][service] += 1
    
    # Daily tracking
    today = datetime.now().strftime("%Y-%m-%d")
    daily_key = f"daily_{today}"
    if daily_key not in stats:
        stats[daily_key] = {"calls": 0, "tokens": 0}
    stats[daily_key]["calls"] += 1
    stats[daily_key]["tokens"] += data.get("tokens", 0)
    
    # Save
    os.makedirs(os.path.dirname(USAGE_FILE), exist_ok=True)
    with open(USAGE_FILE, 'w') as f:
        json.dump(stats, f)
    
    return {"success": True}

@app.post("/api/metrics/usage/reset")
def reset_usage():
    """Reset daily counters"""
    stats = get_usage_stats()
    stats["apiCalls"] = 0
    stats["totalTokens"] = 0
    stats["lastReset"] = datetime.now().isoformat()
    
    today = datetime.now().strftime("%Y-%m-%d")
    stats[f"daily_{today}"] = {"calls": 0, "tokens": 0}
    
    os.makedirs(os.path.dirname(USAGE_FILE), exist_ok=True)
    with open(USAGE_FILE, 'w') as f:
        json.dump(stats, f)
    
    return {"success": True, "message": "Usage reset"}

# ==================== TOKEN OPTIMIZATION ====================

import sys
sys.path.insert(0, '/root/.openclaw/workspace/mibimax-app/backend')
from utils.token_optimizer import optimizer, prompt_optimizer

@app.get("/api/cache/stats")
def cache_stats():
    """Get cache statistics"""
    return optimizer.get_stats()

@app.post("/api/cache/clear")
def cache_clear():
    """Clear cache"""
    count = optimizer.clear_cache(older_than_days=7)
    return {"success": True, "cleared": count}

@app.post("/api/cache/track")
def cache_track(data: dict):
    """Track a cached response"""
    prompt = data.get("prompt", "")
    response = data.get("response", "")
    
    if prompt and response:
        optimizer.save_cached_response(prompt, response)
    
    return {"success": True}

@app.get("/api/cache/get")
def cache_get(prompt: str = ""):
    """Get cached response for prompt"""
    if not prompt:
        return {"cached": False}
    
    cached = optimizer.get_cached_response(prompt)
    
    if cached:
        return {"cached": True, "response": cached}
    
    return {"cached": False}

@app.post("/api/prompts/optimize")
def optimize_prompt(data: dict):
    """Optimize a prompt"""
    prompt = data.get("prompt", "")
    context = data.get("context", "")
    
    if context:
        optimized = prompt_optimizer.create_efficient_prompt(context, prompt)
    else:
        optimized = prompt_optimizer.compress_system_prompt(prompt)
    
    return {
        "original": prompt,
        "optimized": optimized,
        "original_tokens": len(prompt.split()),
        "optimized_tokens": len(optimized.split()),
        "saved_tokens": len(prompt.split()) - len(optimized.split())
    }

# ==================== IMAGE & VIDEO GENERATION ====================

@app.post("/api/generate/image")
def generate_image(data: dict):
    """Generate image using MiniMax image-01 model"""
    prompt = data.get("prompt", "")
    if not prompt:
        return {"error": "Prompt required"}
    
    try:
        import urllib.request
        import base64
        import uuid
        api_key = os.environ.get("MINIMAX_API_KEY", "")
        
        if not api_key:
            return {"error": "MINIMAX_API_KEY not configured"}
        
        payload = {
            "model": "image-01",
            "prompt": prompt,
            "aspect_ratio": data.get("size", "1:1"),
            "response_format": "base64"
        }
        
        req = urllib.request.Request(
            "https://api.minimax.io/v1/image_generation",
            data=json.dumps(payload).encode(),
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            },
            method="POST"
        )
        
        with urllib.request.urlopen(req, timeout=90) as response:
            result = json.loads(response.read().decode())
            
            # Save image to disk
            img_dir = "/root/.openclaw/workspace/data/generated"
            os.makedirs(img_dir, exist_ok=True)
            
            images = result.get("data", {}).get("images", [])
            if images:
                img_data = images[0].get("image_base64", "")
                if img_data:
                    img_id = str(uuid.uuid4())[:8]
                    img_path = f"{img_dir}/{img_id}.png"
                    
                    with open(img_path, "wb") as f:
                        f.write(base64.b64decode(img_data))
                    
                    return {"success": True, "local_path": img_path, "id": img_id, "prompt": prompt}
            
            return {"error": "No image in response"}
            
    except Exception as e:
        return {"error": str(e)}

@app.post("/api/generate/video")
def generate_video(data: dict):
    """Generate video using MiniMax Hailuo model"""
    prompt = data.get("prompt", "")
    if not prompt:
        return {"error": "Prompt required"}
    
    try:
        import urllib.request
        api_key = os.environ.get("MINIMAX_API_KEY", "")
        
        payload = {
            "model": "hailuo-2.3",
            "prompt": prompt,
            "duration": data.get("duration", 6),
            "resolution": data.get("resolution", "768P")
        }
        
        req = urllib.request.Request(
            "https://api.minimax.io/v1/video/generations",
            data=json.dumps(payload).encode(),
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            },
            method="POST"
        )
        
        with urllib.request.urlopen(req, timeout=60) as response:
            result = json.loads(response.read().decode())
            
            video_id = result.get("id", "")
            return {"success": True, "video_id": video_id, "status": "processing"}
            
    except Exception as e:
        return {"error": str(e)}

@app.get("/api/generate/video/{video_id}")
def get_video_status(video_id: str):
    """Check video generation status"""
    try:
        api_key = os.environ.get("MINIMAX_API_KEY", "")
        
        req = urllib.request.Request(
            f"https://api.minimax.io/v1/video/generations/{video_id}",
            headers={"Authorization": f"Bearer {api_key}"}
        )
        
        with urllib.request.urlopen(req, timeout=30) as response:
            result = json.loads(response.read().decode())
            return result
            
    except Exception as e:
        return {"error": str(e)}

# ==================== GENERATED MEDIA ====================

@app.get("/api/media")
def get_media():
    """Get all generated media"""
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT id, prompt_id, prompt_text, media_type, media_url, local_path, created_at FROM generated_media ORDER BY created_at DESC LIMIT 50")
    media = []
    for row in cur.fetchall():
        media.append({
            "id": row[0],
            "prompt_id": row[1],
            "prompt_text": row[2],
            "media_type": row[3],
            "media_url": row[4],
            "local_path": row[5],
            "created_at": row[6].isoformat() if row[6] else None
        })
    cur.close()
    conn.close()
    return media

@app.get("/api/media/{media_id}")
def get_media_by_id(media_id: int):
    """Get specific media"""
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT id, prompt_id, prompt_text, media_type, media_url, local_path, created_at FROM generated_media WHERE modelo = %s", (media_id,))
    row = cur.fetchone()
    if row:
        media = {"id": row[0], "prompt_id": row[1], "prompt_text": row[2], "media_type": row[3], "media_url": row[4], "local_path": row[5], "created_at": row[6].isoformat() if row[6] else None}
    else:
        media = None
    cur.close()
    conn.close()
    return media

@app.post("/api/media/save")
def save_media(data: dict):
    """Save generated image/video to database"""
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO generated_media (prompt_id, prompt_text, media_type, media_url, local_path)
        VALUES (%s, %s, %s, %s, %s) RETURNING id
    """, (
        data.get("prompt_id"),
        data.get("prompt_text"),
        data.get("media_type"),
        data.get("media_url"),
        data.get("local_path")
    ))
    new_id = cur.fetchone()[0]
    conn.commit()
    cur.close()
    conn.close()
    return {"id": new_id, "success": True}

@app.delete("/api/media/{media_id}")
def delete_media(media_id: int):
    """Delete media"""
    conn = get_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM generated_media WHERE modelo = %s", (media_id,))
    conn.commit()
    cur.close()
    conn.close()
    return {"success": True}

# ==================== COMFYUI BRIDGE ====================

@app.post("/api/comfyui/queue")
def queue_comfyui(data: dict):
    """Queue a prompt on remote ComfyUI"""
    prompt = data.get("prompt", "")
    workflow = data.get("workflow", "txt2img")
    
    if not prompt:
        return {"error": "Prompt required"}
    
    try:
        import urllib.request
        # ComfyUI server address (configurable)
        comfyui_host = os.environ.get("COMFYUI_HOST", "http://localhost:8181")
        
        # Standard ComfyUI workflow for txt2img
        workflow_data = {
            "prompt": prompt
        }
        
        req = urllib.request.Request(
            f"{comfyui_host}/prompt",
            data=json.dumps(workflow_data).encode(),
            headers={"Content-Type": "application/json"},
            method="POST"
        )
        
        with urllib.request.urlopen(req, timeout=30) as response:
            result = json.loads(response.read().decode())
            return {"success": True, "prompt_id": result.get("prompt_id"), "status": "queued"}
            
    except Exception as e:
        return {"error": f"ComfyUI no disponible: {str(e)}"}

@app.get("/api/comfyui/status/{prompt_id}")
def check_comfyui_status(prompt_id: str):
    """Check ComfyUI prompt status"""
    try:
        comfyui_host = os.environ.get("COMFYUI_HOST", "http://localhost:8181")
        
        req = urllib.request.Request(
            f"{comfyui_host}/history/{prompt_id}",
            headers={"Content-Type": "application/json"}
        )
        
        with urllib.request.urlopen(req, timeout=30) as response:
            result = json.loads(response.read().decode())
            return result
            
    except Exception as e:
        return {"error": str(e)}

@app.get("/api/comfyui/config")
def get_comfyui_config():
    """Get/Set ComfyUI configuration"""
    return {
        "host": os.environ.get("COMFYUI_HOST", "http://localhost:8181"),
        "status": "configured"
    }

@app.post("/api/comfyui/config")
def set_comfyui_config(data: dict):
    """Set ComfyUI host"""
    os.environ["COMFYUI_HOST"] = data.get("host", "http://localhost:8181")
    return {"success": True, "host": os.environ["COMFYUI_HOST"]}

# ==================== PROMPT QUEUE FOR OTHER OPENCLAW ====================

@app.get("/api/queue/pending")
def get_pending_prompts():
    """Get all prompts waiting to be generated"""
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        SELECT id, idea_inicial, prompt_mejorado, estilo, categoria, created_at 
        FROM prompt_enhancements 
        WHERE id NOT IN (SELECT prompt_id FROM generated_media WHERE prompt_id IS NOT NULL)
        OR id NOT IN (
            SELECT prompt_id FROM generated_media WHERE prompt_id IS NOT NULL AND media_type = 'image'
        )
        ORDER BY created_at DESC 
        LIMIT 20
    """)
    prompts = []
    for row in cur.fetchall():
        prompts.append({
            "id": row[0],
            "idea": row[1],
            "prompt": row[2],
            "estilo": row[3],
            "categoria": row[4],
            "created_at": row[5].isoformat() if row[5] else None
        })
    cur.close()
    conn.close()
    return {"prompts": prompts, "count": len(prompts)}

@app.get("/api/queue/{prompt_id}")
def get_prompt_detail(prompt_id: int):
    """Get a specific prompt by ID"""
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        SELECT id, idea_inicial, prompt_mejorado, estilo, categoria, created_at 
        FROM prompt_enhancements WHERE modelo = %s
    """, (prompt_id,))
    row = cur.fetchone()
    if row:
        prompt = {
            "id": row[0],
            "idea": row[1],
            "prompt": row[2],
            "estilo": row[3],
            "categoria": row[4],
            "created_at": row[5].isoformat() if row[5] else None
        }
    else:
        prompt = None
    cur.close()
    conn.close()
    return prompt

@app.post("/api/queue/{prompt_id}/claim")
def claim_prompt(prompt_id: int):
    """Mark a prompt as 'processing' - other OpenClaw claims it"""
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO generated_media (prompt_id, prompt_text, media_type, media_url, local_path)
        VALUES (%s, (SELECT idea_inicial FROM prompt_enhancements WHERE modelo = %s), 'processing', 'claimed', '')
    """, (prompt_id, prompt_id))
    conn.commit()
    cur.close()
    conn.close()
    return {"success": True, "prompt_id": prompt_id, "status": "processing"}

@app.post("/api/queue/{prompt_id}/complete")
def complete_prompt(prompt_id: int, data: dict = None):
    """Mark prompt as completed with result URL"""
    import sys
    body = data if data else {}
    media_url = body.get("media_url", "")
    local_path = body.get("local_path", "")
    media_type = body.get("media_type", "image")
    
    conn = get_db()
    cur = conn.cursor()
    # Update the processing record to completed
    cur.execute("""
        UPDATE generated_media 
        SET media_type = %s, media_url = %s, local_path = %s
        WHERE prompt_id = %s AND media_url = 'claimed'
    """, (media_type, media_url, local_path, prompt_id))
    conn.commit()
    cur.close()
    conn.close()
    return {"success": True, "prompt_id": prompt_id, "status": "completed"}

@app.get("/api/queue/processed")
def get_processed():
    """Get all processed prompts with results"""
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        SELECT m.id, m.prompt_id, p.idea_inicial, m.media_type, m.media_url, m.local_path, m.created_at
        FROM generated_media m
        LEFT JOIN prompt_enhancements p ON m.prompt_id = p.id
        WHERE m.media_url != 'claimed' AND m.media_url != ''
        ORDER BY m.created_at DESC
        LIMIT 50
    """)
    results = []
    for row in cur.fetchall():
        results.append({
            "id": row[0],
            "prompt_id": row[1],
            "idea": row[2],
            "media_type": row[3],
            "url": row[4] or row[5],
            "created_at": row[6].isoformat() if row[6] else None
        })
    cur.close()
    conn.close()
    return {"results": results, "count": len(results)}

# ==================== RESEARCH / TRENDS ====================

@app.get("/api/research/github/trending")
def github_trending(language: str = ""):
    """Get trending GitHub repositories"""
    try:
        import httpx
        from selectolax.parser import HTMLParser
        
        url = "https://github.com/trending"
        if language:
            url = f"https://github.com/trending/{language}"
        
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
        
        response = httpx.get(url, headers=headers, timeout=30)
        
        if response.status_code != 200:
            return {"error": "GitHub request failed", "status": response.status_code}
        
        parser = HTMLParser(response.text)
        repos = []
        
        for article in parser.css("article"):  # .Box-row
            try:
                h2 = article.css_first("h2")
                if not h2:
                    continue
                    
                a = h2.css_first("a")
                if not a:
                    continue
                
                repo_path = a.attributes.get("href", "").strip("/")
                
                # Get stars
                stars_elem = article.css_first("a[href$='/stargazers']")
                stars = stars_elem.text().strip() if stars_elem else "0"
                
                # Get description
                desc_elem = article.css_first("p")
                description = desc_elem.text().strip() if desc_elem else ""
                
                repos.append({
                    "name": repo_path.split("/")[-1] if "/" in repo_path else repo_path,
                    "full_name": repo_path,
                    "url": f"https://github.com/{repo_path}",
                    "stars": stars,
                    "description": description[:200]
                })
            except Exception as e:
                continue
        
        return {"repos": repos[:25], "count": len(repos)}
        
    except Exception as e:
        return {"error": str(e)}

@app.get("/api/research/github/search")
def github_search(q: str = "", sort: str = "stars"):
    """Search GitHub repositories"""
    try:
        import httpx
        
        headers = {"User-Agent": "Mozilla/5.0"}
        
        response = httpx.get(
            "https://api.github.com/search/repositories",
            params={"q": q, "sort": sort, "per_page": 10},
            headers=headers,
            timeout=30
        )
        
        if response.status_code == 200:
            items = response.json().get("items", [])
            return {
                "repos": [{
                    "name": r["name"],
                    "full_name": r["full_name"],
                    "description": r.get("description", ""),
                    "stars": r["stargazers_count"],
                    "forks": r["forks_count"],
                    "language": r.get("language"),
                    "url": r["html_url"]
                } for r in items],
                "count": len(items)
            }
        
        return {"error": "Search failed", "status": response.status_code}
        
    except Exception as e:
        return {"error": str(e)}

@app.get("/api/research/reddit")
def reddit_search(q: str = "", limit: int = 10):
    """Search Reddit (using web scrape)"""
    try:
        import httpx
        from selectolax.parser import HTMLParser
        
        url = f"https://www.reddit.com/search/?q={q}&limit={limit}"
        headers = {"User-Agent": "Mozilla/5.0"}
        
        response = httpx.get(url, headers=headers, timeout=30)
        
        if response.status_code != 200:
            return {"error": "Reddit request failed", "posts": []}
        
        parser = HTMLParser(response.text)
        posts = []
        
        for post in parser.css("shreddit-post")[:limit]:
            try:
                posts.append({
                    "title": post.attributes.get("post-title", ""),
                    "url": f"https://reddit.com{post.attributes.get('permalink', '')}",
                    "score": post.attributes.get("score", "0"),
                    "subreddit": post.attributes.get("subreddit", ""),
                    "comments": post.attributes.get("num-comments", "0")
                })
            except:
                continue
        
        return {"posts": posts, "count": len(posts)}
        
    except Exception as e:
        return {"error": str(e), "posts": []}

@app.get("/api/research/twitter")
def twitter_search(q: str = ""):
    """Search Twitter - placeholder (requires API)"""
    return {
        "error": "Twitter API requires credentials. Use web search instead.",
        "suggestion": "Use /api/research/web-search?q=topic"
    }

@app.get("/api/research/trends")
def all_trends(q: str = ""):
    """Get trends from all platforms"""
    github = github_trending()
    reddit = reddit_search(q)
    
    return {
        "query": q,
        "github": github.get("repos", [])[:10],
        "reddit": reddit.get("posts", [])[:10],
        "timestamp": str(datetime.now())
    }

# ==================== MODEL GUIDES ====================

@app.get("/api/models")
def get_models():
    """Get all available model guides"""
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT modelo, nombre, descripcion, prompt, parametros, plantilla, ejemplos FROM model_guides ORDER BY nombre")
    models = []
    for row in cur.fetchall():
        models.append({
            "id": row[0],
            "nombre": row[1],
            "descripcion": row[2],
            "parametros": row[4].split(",") if row[3] else [],
            "plantilla": row[5],
            "ejemplos": row[6]
        })
    cur.close()
    conn.close()
    return models


@app.get("/api/models/all")
def get_all_models():
    """Get all model guides"""
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT modelo, nombre, descripcion, prompt, parametros, plantilla, ejemplos FROM model_guides ORDER BY nombre")
    models = []
    for row in cur.fetchall():
        models.append({
            "id": row[0],
            "nombre": row[1],
            "descripcion": row[2] or "",
            "prompt": row[3] or "",
            "parametros": row[4] or "",
            "plantilla": row[5] or "",
            "ejemplos": row[6] or ""
        })
    cur.close()
    conn.close()
    return models


@app.get("/api/models/{model_id}")
def get_model(model_id: str):
    """Get specific model guide"""
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT modelo, nombre, descripcion, prompt, parametros, plantilla, ejemplos FROM model_guides WHERE modelo = %s", (model_id,))
    row = cur.fetchone()
    if row:
        model = {
            "id": row[0],
            "nombre": row[1],
            "descripcion": row[2],
            "prompt": row[3] or "",
            "parametros": row[4] or "",
            "plantilla": row[5] or "",
            "ejemplos": row[6] or ""
        }
    else:
        model = None
    cur.close()
    conn.close()
    return model

@app.post("/api/models")
def create_model(data: dict):
    """Create new model guide"""
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO model_guides (modelo, nombre, descripcion, prompt, parametros, plantilla, ejemplos)
        VALUES (%s, %s, %s, %s, %s, %s, %s) RETURNING modelo
    """, (
        data.get("modelo") or data.get("id"),
        data.get("nombre"),
        data.get("descripcion", ""),
        data.get("parametros", ""),
        data.get("prompt", ""),
        data.get("plantilla", ""),
        data.get("ejemplos", "")
    ))
    new_id = cur.fetchone()[0]
    conn.commit()
    cur.close()
    conn.close()
    return {"modelo": new_id}

@app.post("/api/prompts/enhance-with-model")
def enhance_with_model(data: dict):
    """Enhance prompt using model's template"""
    prompt = data.get("prompt", "")
    model_id = data.get("model", "generico")
    
    if model_id == "generico":
        # Use generic enhancement
        return {"prompt": f"{prompt}, highly detailed, 8k, masterpiece", "model": model_id}
    
    # Get model template
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT plantilla, parametros, prompt FROM model_guides WHERE modelo = %s", (model_id,))
    row = cur.fetchone()
    cur.close()
    conn.close()
    
    if not row:
        return {"prompt": f"{prompt}, highly detailed, 8k", "model": model_id}
    
    template, params = row
    
    # Build enhanced prompt using template
    enhanced = template.replace("{{idea}}", prompt)
    
    # Add default values for missing params
    defaults = {
        "{{lighting}}": "cinematic lighting",
        "{{environment}}": "detailed environment",
        "{{mood}}": "dramatic mood",
        "{{camera_angle}}": "wide angle",
        "{{depth_of_field}}": "shallow depth of field",
        "{{color_grading}}": "vibrant color grading",
        "{{style}}": "photorealistic",
        "{{quality}}": "8K, highly detailed",
        "{{composition}}": "perfect composition",
        "{{details}}": "intricate details",
        "{{aspect_ratio}}": "16:9",
        "{{art_style}}": "digital art",
        "{{render_quality}}": "ultra realistic",
        "{{subject_focus}}": "centered subject",
        "{{background}}": "detailed background",
        "{{weather}}": "clear weather",
        "{{time_of_day}}": "golden hour",
        "{{color_palette}}": "vibrant colors",
        "{{contrast}}": "high contrast",
        "{{sharpness}}": "sharp focus",
        "{{texture}}": "realistic texture"
    }
    
    for key, val in defaults.items():
        enhanced = enhanced.replace(key, val)
    
    return {"prompt": enhanced, "model": model_id}

# ==================== MODEL GUIDES CRUD ====================

    return models


@app.put("/api/models/{model_id}")
def update_model(model_id: str, data: dict):
    """Update a model guide"""
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        UPDATE model_guides 
        SET nombre = %s, descripcion = %s, prompt = %s, parametros = %s, plantilla = %s, ejemplos = %s
        WHERE modelo = %s
    """, (data.get("nombre"), data.get("descripcion"), data.get("prompt", ""), data.get("parametros"), 
          data.get("plantilla"), data.get("ejemplos"), model_id))
    conn.commit()
    cur.close()
    conn.close()
    return {"success": True}

@app.delete("/api/models/{model_id}")
def delete_model(model_id: str):
    """Delete a model guide"""
    conn = get_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM model_guides WHERE modelo = %s", (model_id,))
    conn.commit()
    cur.close()
    conn.close()
    return {"success": True}

# ==================== SMART PROMPT ENHANCEMENT WITH MODEL SYSTEM PROMPT ====================

@app.post("/api/prompts/enhance-smart")
def enhance_prompt_smart(data: dict):
    """Enhance prompt using model's system prompt with MiniMax 2.7"""
    idea = data.get("idea", "")
    model_id = data.get("model", "zimage")
    
    if not idea:
        return {"error": "Idea is required"}
    
    # Get model's system prompt from database
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT modelo, nombre, prompt, plantilla FROM model_guides WHERE modelo = %s", (model_id,))
    row = cur.fetchone()
    cur.close()
    conn.close()
    
    model_info = {
        "id": row[0] if row else model_id,
        "nombre": row[1] if row else "Unknown",
        "system_prompt": row[2] if row else None,
        "plantilla": row[3] if row else None
    }
    
    # If model has a system prompt, use MiniMax 2.7 to enhance
    if model_info["system_prompt"]:
        try:
            api_key = os.environ.get("MINIMAX_API_KEY", "")
            if api_key:
                import urllib.request
                import urllib.error
                
                # Use MiniMax API with model's system prompt
                payload = {
                    "model": "MiniMax-M2.7",
                    "messages": [
                        {"role": "system", "content": model_info["system_prompt"]},
                        {"role": "user", "content": "Enhance this concept following the instructions above.\n\nCONCEPTO: " + idea}
                    ],
                    "max_tokens": 1000,
                    "temperature": 0.7
                }
                
                req = urllib.request.Request(
                    "https://api.minimax.io/anthropic/v1/messages",
                    data=json.dumps(payload).encode(),
                    headers={
                        "Authorization": f"Bearer {api_key}",
                        "Content-Type": "application/json",
                        "anthropic-version": "2023-06-01"
                    },
                    method="POST"
                )
                
                with urllib.request.urlopen(req, timeout=60) as response:
                    result_data = json.loads(response.read().decode())
                    # Parse MiniMax response format - content is array with type: "text" or "thinking"
                    content_list = result_data.get("content", [])
                    enhanced = ""
                    for item in content_list:
                        if item.get("type") == "text":
                            enhanced = item.get("text", "").strip()
                            break
                    if enhanced:
                        return {"prompt": enhanced, "model": model_id, "method": "minimax"}
            
            # Fallback: Use template-based enhancement
            return template_enhance(idea, model_info)
            
        except Exception as e:
            print(f"MiniMax error: {e}")
            return template_enhance(idea, model_info)
    else:
        # No system prompt, use template-based enhancement
        return template_enhance(idea, model_info)

def template_enhance(idea, model_info):
    """Fallback template-based enhancement"""
    template = model_info.get("plantilla", "") or "{{idea}}, high quality, detailed, 8k"
    
    defaults = {
        "{{idea}}": idea,
        "{{lighting}}": "cinematic lighting",
        "{{environment}}": "detailed environment",
        "{{mood}}": "dramatic mood",
        "{{camera_angle}}": "wide angle",
        "{{depth_of_field}}": "shallow depth of field",
        "{{color_grading}}": "vibrant color grading",
        "{{style}}": "photorealistic",
        "{{quality}}": "8K, highly detailed",
        "{{composition}}": "perfect composition",
        "{{details}}": "intricate details",
        "{{aspect_ratio}}": "16:9",
        "{{art_style}}": "digital art",
        "{{render_quality}}": "ultra realistic",
        "{{subject_focus}}": "centered subject",
        "{{background}}": "detailed background",
        "{{weather}}": "clear weather",
        "{{time_of_day}}": "golden hour",
        "{{color_palette}}": "vibrant colors",
        "{{contrast}}": "high contrast",
        "{{sharpness}}": "sharp focus",
        "{{texture}}": "realistic texture"
    }
    
    enhanced = template
    for key, val in defaults.items():
        enhanced = enhanced.replace(key, val)
    
    return {"prompt": enhanced, "model": model_info["id"], "method": "template"}
