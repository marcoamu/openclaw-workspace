"""
Creators API - Full CRUD operations
"""

from fastapi import APIRouter, HTTPException
import psycopg2
from pydantic import BaseModel

router = APIRouter()

# Database connection
DB_URL = "postgresql://postgres:postgres@localhost:5432/knowledge_base"

def get_db():
    return psycopg2.connect(DB_URL)

# Models
class Creator(BaseModel):
    platform: str
    username: str
    display: str = ""
    url: str = ""
    categoria: str = "General"
    puntuacion: int = 5
    followers: int = 0

# TikTok endpoints
@router.get("/api/creators/tiktok")
def get_tiktok():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        SELECT username, display_name, followers, categoria, puntuacion, foto_url, descripcion, fecha_alta 
        FROM tiktok_creators ORDER BY puntuacion DESC
    """)
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return [{
        "name": r[0], "display": r[1], "followers": r[2], "categoria": r[3], 
        "score": r[4], "photo": r[5], "description": r[6], "fecha": str(r[7]) if r[7] else ""
    } for r in rows]

@router.post("/api/creators/tiktok")
def add_tiktok(creator: Creator):
    conn = get_db()
    cur = conn.cursor()
    try:
        cur.execute("""
            INSERT INTO tiktok_creators (username, display_name, followers, categoria, puntuacion, foto_url, descripcion, fecha_alta, activo)
            VALUES (%s, %s, %s, %s, %s, %s, %s, NOW(), true)
            ON CONFLICT (username) DO UPDATE SET 
                display_name = EXCLUDED.display_name,
                followers = EXCLUDED.followers,
                categoria = EXCLUDED.categoria,
                puntuacion = EXCLUDED.puntuacion
            RETURNING username
        """, (creator.username, creator.display, creator.followers, creator.categoria, creator.puntuacion, creator.url, creator.description if hasattr(creator, 'description') else ""))
        conn.commit()
        return {"success": True, "username": creator.username}
    except Exception as e:
        return {"success": False, "error": str(e)}
    finally:
        cur.close()
        conn.close()

@router.delete("/api/creators/tiktok/{username}")
def delete_tiktok(username: str):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM tiktok_creators WHERE username = %s", (username,))
    conn.commit()
    cur.close()
    conn.close()
    return {"success": True}

# YouTube endpoints
@router.get("/api/creators/youtube")
def get_youtube():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT channel_name, foto_url, subscribers, categoria, puntuacion, descripcion, fecha_alta FROM youtube_creators ORDER BY puntuacion DESC")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return [{"name": r[0], "photo": r[1], "followers": r[2], "categoria": r[3], "score": r[4], "description": r[5], "fecha": str(r[6]) if r[6] else ""} for r in rows]

@router.post("/api/creators/youtube")
def add_youtube(creator: Creator):
    conn = get_db()
    cur = conn.cursor()
    try:
        cur.execute("""
            INSERT INTO youtube_creators (channel_name, foto_url, subscribers, categoria, puntuacion, descripcion, fecha_alta, activo)
            VALUES (%s, %s, %s, %s, %s, %s, NOW(), true)
            ON CONFLICT (channel_name) DO UPDATE SET 
                foto_url = EXCLUDED.foto_url,
                subscribers = EXCLUDED.subscribers,
                categoria = EXCLUDED.categoria,
                puntuacion = EXCLUDED.puntuacion
            RETURNING channel_name
        """, (creator.username, creator.url, creator.followers, creator.categoria, creator.puntuacion, ""))
        conn.commit()
        return {"success": True, "username": creator.username}
    except Exception as e:
        return {"success": False, "error": str(e)}
    finally:
        cur.close()
        conn.close()

@router.delete("/api/creators/youtube/{username}")
def delete_youtube(username: str):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM youtube_creators WHERE channel_name = %s", (username,))
    conn.commit()
    cur.close()
    conn.close()
    return {"success": True}

# LinkedIn endpoints
@router.get("/api/creators/linkedin")
def get_linkedin():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT username, display_name, seguidores, categoria, puntuacion, foto_url, descripcion, fecha_alta FROM linkedin_creators ORDER BY puntuacion DESC")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return [{"name": r[0], "display": r[1], "followers": r[2], "categoria": r[3], "score": r[4], "photo": r[5], "description": r[6], "fecha": str(r[7]) if r[7] else ""} for r in rows]

@router.post("/api/creators/linkedin")
def add_linkedin(creator: Creator):
    conn = get_db()
    cur = conn.cursor()
    try:
        cur.execute("""
            INSERT INTO linkedin_creators (username, display_name, seguidores, categoria, puntuacion, foto_url, descripcion, fecha_alta, activo)
            VALUES (%s, %s, %s, %s, %s, %s, %s, NOW(), true)
            ON CONFLICT (username) DO UPDATE SET 
                display_name = EXCLUDED.display_name,
                seguidores = EXCLUDED.seguidores,
                categoria = EXCLUDED.categoria,
                puntuacion = EXCLUDED.puntuacion
            RETURNING username
        """, (creator.username, creator.display, creator.followers, creator.categoria, creator.puntuacion, creator.url, ""))
        conn.commit()
        return {"success": True, "username": creator.username}
    except Exception as e:
        return {"success": False, "error": str(e)}
    finally:
        cur.close()
        conn.close()

@router.delete("/api/creators/linkedin/{username}")
def delete_linkedin(username: str):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM linkedin_creators WHERE username = %s", (username,))
    conn.commit()
    cur.close()
    conn.close()
    return {"success": True}

# Extraction endpoint (from URL)
@router.post("/api/creators/extract")
def extract_creator(data: dict):
    import requests
    url = data.get("url", "")
    platform = data.get("platform", "tiktok")
    
    try:
        # Use Jina AI to extract
        jina_url = f"https://r.jina.ai/{url}"
        response = requests.get(jina_url, timeout=10)
        content = response.text
        
        # Parse content
        import re
        name_match = re.search(r'@(\w+)', url)
        username = name_match.group(1) if name_match else url.split("/")[-1]
        
        return {
            "username": username,
            "display": username,
            "followers": 0,
            "categoria": "General",
            "score": 5,
            "url": url,
            "description": content[:500]
        }
    except Exception as e:
        return {"error": str(e)}
