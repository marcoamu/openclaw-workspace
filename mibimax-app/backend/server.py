"""FastAPI Server - Complete"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import psycopg2
import os

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

DB_URL = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/knowledge_base")

def get_db():
    return psycopg2.connect(DB_URL)

class Creator(BaseModel):
    username: str
    display: str = ""
    categoria: str = "General"
    puntuacion: int = 5
    followers: int = 0

# CREATORS
@app.get("/api/creators/tiktok")
def get_tiktok():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT username, display_name, followers, puntuacion, url FROM tiktok_creators ORDER BY puntuacion DESC")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return [{"name": r[0], "display": r[1], "followers": r[2], "score": r[3], "url": r[4]} for r in rows]

@app.post("/api/creators/tiktok")
def add_tiktok(c: Creator):
    import requests, re
    # Try to fetch info (may fail for TikTok due to blocking)
    try:
        r = requests.get(f"https://r.jina.ai/https://www.tiktok.com/@{c.username}", timeout=10)
        if r.status_code == 200 and "blocked" not in r.text.lower():
            text = r.text
            follow = re.search(r'([\d,]+)\s*followers', text, re.I)
            if follow: c.followers = int(follow.group(1).replace(',',''))
    except: pass
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT username FROM tiktok_creators WHERE username = %s", (c.username,))
    if cur.fetchone():
        return {"error": "Ya existe"}
    cur.execute("INSERT INTO tiktok_creators (username, display_name, followers, categoria, puntuacion, activo, fecha_alta) VALUES (%s,%s,%s,%s,%s,true,NOW())", (c.username, c.display, c.followers, c.categoria, c.puntuacion))
    conn.commit()
    cur.close()
    conn.close()
    return {"success": True}

@app.delete("/api/creators/tiktok/{u}")
def delete_tiktok(u: str):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM tiktok_creators WHERE username = %s", (u,))
    conn.commit()
    cur.close()
    conn.close()
    return {"success": True}

@app.get("/api/creators/youtube")
def get_youtube():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT channel_name, subscribers, puntuacion, url FROM youtube_creators ORDER BY puntuacion DESC")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return [{"name": r[0], "followers": r[1], "score": r[2]} for r in rows]

@app.post("/api/creators/youtube")
def add_youtube(c: Creator):
    import requests, re
    try:
        r = requests.get(f"https://r.jina.ai/https://www.youtube.com/@{c.username}", timeout=15)
        if r.status_code == 200:
            text = r.text
            follow = re.search(r'([\d,]+)\s*subscribers', text, re.I)
            if follow: c.followers = int(follow.group(1).replace(',',''))
    except: pass
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT channel_name FROM youtube_creators WHERE channel_name = %s", (c.username,))
    if cur.fetchone():
        return {"error": "Ya existe"}
    cur.execute("INSERT INTO youtube_creators (channel_name, subscribers, categoria, puntuacion, activo, fecha_alta) VALUES (%s,%s,%s,%s,true,NOW())", (c.username, c.followers, c.categoria, c.puntuacion))
    conn.commit()
    cur.close()
    conn.close()
    return {"success": True}

@app.delete("/api/creators/youtube/{u}")
def delete_youtube(u: str):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM youtube_creators WHERE channel_name = %s", (u,))
    conn.commit()
    cur.close()
    conn.close()
    return {"success": True}

@app.get("/api/creators/linkedin")
def get_linkedin():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT username, display_name, seguidores, puntuacion, url FROM linkedin_creators ORDER BY puntuacion DESC")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return [{"name": r[0], "display": r[1], "followers": r[2], "score": r[3], "url": r[4]} for r in rows]

@app.post("/api/creators/linkedin")
def add_linkedin(c: Creator):
    import requests, re
    try:
        r = requests.get(f"https://r.jina.ai/https://www.linkedin.com/in/{c.username}", timeout=15)
        if r.status_code == 200:
            text = r.text
            follow = re.search(r'([\d,]+)\s*connections?', text, re.I)
            if follow: c.followers = int(follow.group(1).replace(',',''))
    except: pass
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT username FROM linkedin_creators WHERE username = %s", (c.username,))
    if cur.fetchone():
        return {"error": "Ya existe"}
    cur.execute("INSERT INTO linkedin_creators (username, display_name, seguidores, categoria, puntuacion, activo, fecha_alta) VALUES (%s,%s,%s,%s,%s,true,NOW())", (c.username, c.display, c.followers, c.categoria, c.puntuacion))
    conn.commit()
    cur.close()
    conn.close()
    return {"success": True}

@app.delete("/api/creators/linkedin/{u}")
def delete_linkedin(u: str):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM linkedin_creators WHERE username = %s", (u,))
    conn.commit()
    cur.close()
    conn.close()
    return {"success": True}

# FINANZAS
@app.get("/api/finanzas/summary")
def finanzas_summary():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT COALESCE(SUM(CASE WHEN tipo = 'ingreso' THEN monto ELSE 0 END), 0), COALESCE(SUM(CASE WHEN tipo = 'egreso' THEN ABS(monto) ELSE 0 END), 0) FROM transacciones")
    row = cur.fetchone()
    cur.close()
    conn.close()
    return {"ingresos": float(row[0] or 0), "gastos": float(row[1] or 0), "balance": float(row[0] or 0) - float(row[1] or 0)}

@app.get("/api/finanzas/transacciones")
def transacciones(limit: int = 50):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT id, fecha, descripcion, monto, tipo, categoria, mes, anio FROM transacciones ORDER BY fecha DESC LIMIT %s", (limit,))
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return [{"id": r[0], "fecha": str(r[1]), "descripcion": r[2], "monto": float(r[3]), "tipo": r[4], "categoria": r[5], "mes": r[6], "anio": r[7]} for r in rows]

@app.get("/api/finanzas/transacciones-sin-cat")
def transacciones_sin_cat():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT id, fecha, descripcion, monto, tipo FROM transacciones WHERE categoria IS NULL OR categoria = 'General' OR categoria = '' ORDER BY fecha DESC LIMIT 100")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return [{"id": r[0], "fecha": str(r[1]), "descripcion": r[2], "monto": float(r[3]), "tipo": r[4]} for r in rows]

@app.get("/api/finanzas/categorias")
def get_categorias():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT id, nombre, tipo, color, icono FROM categorias_financieras ORDER BY nombre")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return [{"id": r[0], "nombre": r[1], "tipo": r[2], "color": r[3], "icono": r[4]} for r in rows]

@app.post("/api/finanzas/categorias")
def create_categoria(data: dict):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("INSERT INTO categorias_financieras (nombre, tipo, color, icono) VALUES (%s, %s, %s, %s)", (data.get('nombre'), data.get('tipo'), data.get('color', '#8b5cf6'), data.get('icono', '📁')))
    conn.commit()
    cur.close()
    conn.close()
    return {"success": True}

@app.delete("/api/finanzas/categorias/{id}")
def delete_categoria(id: int):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM categorias_financieras WHERE id = %s", (id,))
    conn.commit()
    cur.close()
    conn.close()
    return {"success": True}

@app.get("/api/finanzas/periodos")
def get_periodos():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT DISTINCT anio, mes FROM transacciones ORDER BY anio DESC, mes DESC")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return [{"anio": r[0], "mes": r[1]} for r in rows]

@app.post("/api/finanzas/transacciones")
def add_transaccion(data: dict):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("INSERT INTO transacciones (fecha, descripcion, monto, tipo, categoria, mes, anio) VALUES (%s, %s, %s, %s, %s, %s, %s)", (data.get('fecha'), data.get('descripcion'), data.get('monto'), data.get('tipo'), data.get('categoria', 'General'), data.get('mes', 3), data.get('anio', 2026)))
    conn.commit()
    cur.close()
    conn.close()
    return {"success": True}

@app.delete("/api/finanzas/transacciones/{id}")
def delete_transaccion(id: int):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM transacciones WHERE id = %s", (id,))
    conn.commit()
    cur.close()
    conn.close()
    return {"success": True}

@app.put("/api/finanzas/transacciones/{id}/categoria")
def update_tx_categoria(id: int, data: dict):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("UPDATE transacciones SET categoria = %s WHERE id = %s", (data.get('categoria'), id))
    conn.commit()
    cur.close()
    conn.close()
    return {"success": True}

@app.post("/api/finanzas/aplicar-regla")
def aplicar_regla(data: dict):
    palabra = data.get('palabra', '').lower()
    categoria = data.get('categoria')
    conn = get_db()
    cur = conn.cursor()
    cur.execute("UPDATE transacciones SET categoria = %s WHERE LOWER(descripcion) LIKE %s", (categoria, '%' + palabra + '%'))
    conn.commit()
    updated = cur.rowcount
    try:
        cur.execute("INSERT INTO categorias_reglas (palabra, categoria) VALUES (%s, %s)", (palabra, categoria))
        conn.commit()
    except:
        pass
    cur.close()
    conn.close()
    return {"success": True, "actualizadas": updated}

@app.get("/api/finanzas/reglas")
def get_reglas():
    conn = get_db()
    cur = conn.cursor()
    try:
        cur.execute("SELECT palabra, categoria FROM categorias_reglas ORDER BY palabra")
        rows = cur.fetchall()
        cur.close()
        conn.close()
        return [{"palabra": r[0], "categoria": r[1]} for r in rows]
    except:
        cur.close()
        conn.close()
        return []

@app.post("/api/finanzas/reglas")
def create_regla(data: dict):
    conn = get_db()
    cur = conn.cursor()
    try:
        cur.execute("INSERT INTO categorias_reglas (palabra, categoria) VALUES (%s, %s)", (data.get('palabra'), data.get('categoria')))
        conn.commit()
        cur.close()
        conn.close()
        return {"success": True}
    except:
        cur.close()
        conn.close()
        return {"error": "Ya existe"}

@app.delete("/api/finanzas/reglas/{palabra}")
def delete_regla(palabra: str):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM categorias_reglas WHERE palabra = %s", (palabra,))
    conn.commit()
    cur.close()
    conn.close()
    return {"success": True}

# CONTENT
@app.get("/api/content")
def get_content():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT id, plataforma, titulo, creator_id, video_url, fecha_extraccion, views, likes, fecha_publicacion, calificacion, transcripcion FROM content_tracking ORDER BY fecha_extraccion DESC LIMIT 100")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return {
        "tiktok": [{"id": r[0], "plataforma": r[1], "titulo": r[2], "creator_id": r[3], "video_url": r[4], "fecha_extraccion": str(r[5]), "views": r[6], "likes": r[7], "fecha_publicacion": str(r[8]) if r[8] else None, "calificacion": r[9], "transcripcion": r[10]} for r in rows if r[1] == 'tiktok'],
        "youtube": [{"id": r[0], "plataforma": r[1], "titulo": r[2], "creator_id": r[3], "video_url": r[4], "fecha_extraccion": str(r[5]), "views": r[6], "likes": r[7], "fecha_publicacion": str(r[8]) if r[8] else None, "calificacion": r[9], "transcripcion": r[10]} for r in rows if r[1] == 'youtube'],
        "linkedin": [{"id": r[0], "plataforma": r[1], "titulo": r[2], "creator_id": r[3], "video_url": r[4], "fecha_extraccion": str(r[5]), "views": r[6], "likes": r[7], "fecha_publicacion": str(r[8]) if r[8] else None, "calificacion": r[9], "transcripcion": r[10]} for r in rows if r[1] == 'linkedin']
    }

# Agent update endpoint
@app.post("/api/creators/{platform}/actualizar")
def actualizar_creador(platform: str, username: str):
    import requests, re
    try:
        if platform == "tiktok": 
            # TikTok blocked - try alternative
            url = f"https://www.tiktok.com/@{username}"
            r = requests.get(f"https://r.jina.ai/{url}", timeout=15)
            if r.status_code == 200 and "blocked" not in r.text.lower():
                text = r.text
            else:
                # Use TikTok API alternative
                r = requests.get(f"https://api.tiktok.com/v1/user/{username}", timeout=10)
                text = r.text if r.status_code == 200 else ""
        elif platform == "youtube": 
            url = f"https://www.youtube.com/@{username}"
            r = requests.get(f"https://r.jina.ai/{url}", timeout=15)
            text = r.text if r.status_code == 200 else ""
        elif platform == "linkedin": 
            url = f"https://www.linkedin.com/in/{username}"
            r = requests.get(f"https://r.jina.ai/{url}", timeout=15)
            text = r.text if r.status_code == 200 else ""
        else: 
            return {"error": "Plataforma no soportada"}
        
        if r.status_code == 200 and text:
            text = r.text
            follow = re.search(r'([\d,]+)\s*(followers|subs|seguidores)', text, re.I)
            followers = int(follow.group(1).replace(',','')) if follow else 0
            
            conn = get_db()
            cur = conn.cursor()
            if platform == "tiktok":
                cur.execute("UPDATE tiktok_creators SET followers = %s WHERE username = %s", (followers, username))
            elif platform == "youtube":
                cur.execute("UPDATE youtube_creators SET subscribers = %s WHERE channel_name = %s", (followers, username))
            elif platform == "linkedin":
                cur.execute("UPDATE linkedin_creators SET seguidores = %s WHERE username = %s", (followers, username))
            conn.commit()
            cur.close()
            conn.close()
            return {"success": True, "followers": followers, "platform": platform, "username": username}
        return {"error": "No se pudo obtener info"}
    except Exception as e:
        return {"error": str(e)}


# Extract latest videos from a creator
@app.post("/api/creators/{platform}/extraer-videos")
def extraer_videos(platform: str, username: str):
    """Extrae los últimos videos de un creador"""
    import subprocess
    import json
    
    result = {"success": False, "videos": [], "nuevos": 0, "duplicados": 0}
    
    try:
        if platform not in ["tiktok", "youtube", "linkedin"]:
            return {"error": "Solo TikTok y YouTube soportados"}
        
        # Get videos using yt-dlp
        if platform == "tiktok":
            url = f"https://www.tiktok.com/@{username}"
        elif platform == "youtube":
            url = f"https://www.youtube.com/@{username}"
        else:
            url = f"https://www.linkedin.com/in/{username}"
        
        cmd = f'yt-dlp "{url}" --dump-json --flat-playlist --max-downloads 5 2>/dev/null'
        output = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=60)
        
        videos = []
        for line in output.stdout.split('\n'):
            if line.strip():
                try:
                    v = json.loads(line)
                    videos.append(v)
                except: pass
        
        conn = get_db()
        cur = conn.cursor()
        
        for v in videos:
            video_id = v.get('id', '')
            
            # Check if already exists
            cur.execute("SELECT id FROM content_tracking WHERE video_url LIKE %s", (f'%{video_id}%',))
            if cur.fetchone():
                result["duplicados"] += 1
                continue
            
            # Insert new video
            titulo = v.get('title', '')[:200]
            video_url = v.get('url', '')
            views = v.get('view_count', 0)
            likes = v.get('like_count', 0)
            
            # Get creator UUID
            cur.execute("SELECT id FROM tiktok_creators WHERE username = %s", (username,))
            creator_row = cur.fetchone()
            if not creator_row:
                cur.execute("SELECT id FROM youtube_creators WHERE channel_name = %s", (username,))
                creator_row = cur.fetchone()
            creator_id = creator_row[0] if creator_row else None
            
            cur.execute("""
                INSERT INTO content_tracking (plataforma, titulo, video_url, views, likes, fecha_extraccion, creator_id)
                VALUES (%s, %s, %s, %s, %s, NOW(), %s)
            """, (platform, titulo, video_url, views, likes, creator_id))
            result["nuevos"] += 1
        
        conn.commit()
        cur.close()
        conn.close()
        
        result["success"] = True
        result["videos"] = result["nuevos"]
        
    except Exception as e:
        result["error"] = str(e)
    
    return result



# Delete content
@app.delete("/api/content/{id}")
def delete_content(id: str):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM content_tracking WHERE id = %s", (id,))
    conn.commit()
    cur.close()
    conn.close()
    return {"success": True}

# Transcribe content
@app.post("/api/content/{id}/transcribe")
def transcribe_content(id: str):
    import subprocess
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT video_url, plataforma FROM content_tracking WHERE id = %s", (id,))
    row = cur.fetchone()
    if not row:
        return {"error": "No encontrado"}
    
    video_url, plataforma = row[0], row[1]
    cur.execute("UPDATE content_tracking SET transcripcion_status = 'processing' WHERE id = %s", (id,))
    conn.commit()
    
    try:
        # Use yt-dlp to get transcript
        cmd = f'yt-dlp --write-subs --skip-download "{video_url}" -o /tmp/%(id)s 2>/dev/null'
        subprocess.run(cmd, shell=True, timeout=60)
        
        cur.execute("UPDATE content_tracking SET transcripcion_status = 'completed' WHERE id = %s", (id,))
        conn.commit()
        result = {"success": True, "message": "Transcripción iniciada"}
    except Exception as e:
        cur.execute("UPDATE content_tracking SET transcripcion_status = 'failed' WHERE id = %s", (id,))
        conn.commit()
        result = {"error": str(e)}
    
    cur.close()
    conn.close()
    return result


# Update content
@app.put("/api/content/{id}")
def update_content(id: str, data: dict):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        UPDATE content_tracking 
        SET titulo = %s, fecha_publicacion = %s, calificacion = %s, transcripcion = %s
        WHERE id = %s
    """, (data.get('titulo'), data.get('fecha_publicacion'), data.get('calificacion'), data.get('transcripcion'), id))
    conn.commit()
    cur.close()
    conn.close()
    return {"success": True}


# Extract content by rules
@app.post("/api/creators/extraer-reglas")
def extraer_por_reglas():
    """Extrae contenido de todos los creadores basado en reglas"""
    import subprocess
    import json
    
    conn = get_db()
    cur = conn.cursor()
    
    # Get all creators
    cur.execute("SELECT username, 'tiktok' as platform FROM tiktok_creators WHERE activo = true")
    tiktok = [{"username": r[0], "platform": r[1]} for r in cur.fetchall()]
    
    cur.execute("SELECT channel_name, 'youtube' as platform FROM youtube_creators WHERE activo = true")
    youtube = [{"username": r[0], "platform": r[1]} for r in cur.fetchall()]
    
    cur.execute("SELECT username, 'linkedin' as platform FROM linkedin_creators WHERE activo = true")
    linkedin = [{"username": r[0], "platform": r[1]} for r in cur.fetchall()]
    
    creators = tiktok + youtube + linkedin
    
    results = {"extraidos": 0, "duplicados": 0, "errores": 0, "detalles": []}
    
    for c in creators:
        try:
            platform = c["platform"]
            username = c["username"]
            
            if platform == "tiktok":
                url = f"https://www.tiktok.com/@{username}"
            elif platform == "youtube":
                url = f"https://www.youtube.com/@{username}"
            else:
                url = f"https://www.linkedin.com/in/{username}"
            
            cmd = f'yt-dlp "{url}" --dump-json --flat-playlist --max-downloads 5 2>/dev/null'
            output = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=60)
            
            videos = []
            for line in output.stdout.split('\n'):
                if line.strip():
                    try:
                        v = json.loads(line)
                        videos.append(v)
                    except: pass
            
            for v in videos:
                video_id = v.get('id', '')
                
                cur.execute("SELECT id FROM content_tracking WHERE video_url LIKE %s", (f'%{video_id}%',))
                if cur.fetchone():
                    results["duplicados"] += 1
                    continue
                
                titulo = v.get('title', '')[:200]
                video_url = v.get('url', '')
                views = v.get('view_count', 0)
                likes = v.get('like_count', 0)
                
                # Get creator_id
                if platform == "tiktok":
                    cur.execute("SELECT id FROM tiktok_creators WHERE username = %s", (username,))
                elif platform == "youtube":
                    cur.execute("SELECT id FROM youtube_creators WHERE channel_name = %s", (username,))
                else:
                    cur.execute("SELECT id FROM linkedin_creators WHERE username = %s", (username,))
                
                creator_row = cur.fetchone()
                creator_id = creator_row[0] if creator_row else None
                
                cur.execute("""
                    INSERT INTO content_tracking (plataforma, titulo, video_url, views, likes, fecha_extraccion, creator_id)
                    VALUES (%s, %s, %s, %s, %s, NOW(), %s)
                """, (platform, titulo, video_url, views, likes, creator_id))
                results["extraidos"] += 1
            
            conn.commit()
            results["detalles"].append(f"{username}: {len(videos)} videos")
            
        except Exception as e:
            results["errores"] += 1
            results["detalles"].append(f"{c['username']}: Error - {str(e)[:50]}")
    
    cur.close()
    conn.close()
    return results
@app.get("/health")
def health():
    return {"status": "ok"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)



# Agent update endpoint for creators
@app.post("/api/creators/{platform}/actualizar")
def actualizar_creador(platform: str, username: str):
    """Actualiza información del creador usando scraping/AI"""
    import requests
    import json
    
    result = {"success": False, "message": ""}
    
    try:
        if platform == "tiktok":
            url = f"https://www.tiktok.com/@{username}"
        elif platform == "youtube":
            url = f"https://www.youtube.com/@{username}"
        elif platform == "linkedin":
            url = f"https://www.linkedin.com/in/{username}"
        else:
            return {"error": "Plataforma no soportada"}
        
        # Use Jina AI to scrape
        scraper_url = f"https://r.jina.ai/{url}"
        response = requests.get(scraper_url, timeout=30)
        
        if response.status_code == 200:
            text = response.text
            
            # Extract followers (simplified)
            followers = 0
            import re
            follow_match = re.search(r'([\d,]+)\s*(followers|subscribers|seguidores)', text, re.IGNORECASE)
            if follow_match:
                followers = int(follow_match.group(1).replace(',', ''))
            
            # Use Ollama to analyze content type and generate description
            try:
                import subprocess
                prompt = f"Analiza este perfil de {platform} y dime: 1) Tipo de contenido (ej: educación, entretenimiento, tecnología) 2) Una descripción breve del creador. Formato: TIPO: xxx | DESCRIPCION: xxx"
                proc = subprocess.run(
                    ["python3", "-c", f"import ollama; print(ollama.generate('llama3.2:1b', '{prompt}\\n\\n{text[:2000]}')['response'])"],
                    capture_output=True, text=True, timeout=60
                )
                analysis = proc.stdout.strip() if proc.stdout else ""
            except:
                analysis = ""
            
            # Update database
            conn = get_db()
            cur = conn.cursor()
            if platform == "tiktok":
                cur.execute("UPDATE tiktok_creators SET display_name = %s, followers = %s WHERE username = %s", 
                           (analysis[:100] if analysis else username, followers, username))
            elif platform == "youtube":
                cur.execute("UPDATE youtube_creators SET categoria = %s WHERE channel_name = %s", 
                           (analysis.split('TIPO:')[1].split('|')[0].strip() if 'TIPO:' in analysis else 'General', username))
            conn.commit()
            cur.close()
            conn.close()
            
            result = {"success": True, "message": f"Actualizado: {followers} followers", "analysis": analysis}
        else:
            result = {"message": "No se pudo obtener información"}
    except Exception as e:
        result = {"message": str(e)}
    
    return result

