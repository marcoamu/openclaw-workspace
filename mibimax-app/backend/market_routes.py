from fastapi import APIRouter
import requests
import psycopg2
import os

router = APIRouter()

DB_URL = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/knowledge_base")

def get_db():
    return psycopg2.connect(DB_URL)

@router.get("/api/market/summary")
def get_market_summary():
    result = {"crypto": {}, "stocks": {}}
    
    # Crypto
    try:
        r = requests.get("https://api.coingecko.com/api/v3/simple/price?ids=bitcoin,ethereum,solana&vs_currencies=eur", timeout=5)
        if r.status_code == 200:
            data = r.json()
            result["crypto"] = {"BTC": data.get("bitcoin",{}).get("eur",0), "ETH": data.get("ethereum",{}).get("eur",0), "SOL": data.get("solana",{}).get("eur",0)}
    except:
        pass
    
    return result

from fastapi import Query
@router.get("/api/research-links")
def get_research_links():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT id, url, titulo, tipo, categoria, estado, created_at FROM research_links ORDER BY created_at DESC LIMIT 50")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return [{"id": r[0], "url": r[1], "titulo": r[2], "tipo": r[3], "categoria": r[4], "estado": r[5], "created_at": str(r[6]) if r[6] else None} for r in rows]

@router.post("/api/research-links")
def add_research_link(data: dict):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO research_links (url, titulo, tipo, categoria, estado, created_at)
        VALUES (%s, %s, %s, %s, %s, NOW())
        RETURNING id
    """, (data.get("url"), data.get("titulo"), data.get("tipo"), data.get("categoria"), data.get("estado", "pendiente")))
    new_id = cur.fetchone()[0]
    conn.commit()
    cur.close()
    conn.close()
    return {"id": new_id, "success": True}

@router.delete("/api/research-links/{id}")
def delete_research_link(id: int):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM research_links WHERE id = %s", (id,))
    conn.commit()
    cur.close()
    conn.close()
    return {"success": True}

# ===== TAVILY RESEARCH =====
def research_search(query: str):
    import requests
    
    API_KEY = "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"
    
    try:
        r = requests.post(
            "https://api.tavily.com/search",
            json={"query": query, "api_key": API_KEY, "max_results": 10},
            timeout=15
        )
        if r.status_code == 200:
            data = r.json()
            results = []
            for item in data.get("results", []):
                results.append({
                    "title": item.get("title", ""),
                    "url": item.get("url", ""),
                    "content": item.get("content", "")[:200],
                    "score": item.get("score", 0)
                })
            return {"query": query, "results": results}
        else:
            return {"error": r.text}
    except Exception as e:
        return {"error": str(e)}

@router.post("/api/research/search")
def research_search(query: str):
    import requests
    
    API_KEY = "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"
    
    try:
        r = requests.post(
            "https://api.tavily.com/search",
            json={"query": query, "api_key": API_KEY, "max_results": 10},
            timeout=15
        )
        if r.status_code == 200:
            data = r.json()
            results = []
            for item in data.get("results", []):
                results.append({
                    "title": item.get("title", ""),
                    "url": item.get("url", ""),
                    "content": item.get("content", "")[:200],
                    "score": item.get("score", 0)
                })
            return {"query": query, "results": results}
        else:
            return {"error": r.text}
    except Exception as e:
        return {"error": str(e)}



@router.get("/api/test")
def test_endpoint():
    return {"test": "ok", "message": "Backend working!"}


# ===== LOGIN =====
@router.post("/api/login")
def login(data: dict):
    import psycopg2
    
    conn = psycopg2.connect("postgresql://postgres:postgres@localhost:5432/knowledge_base")
    cur = conn.cursor()
    
    cur.execute("SELECT id, username, password FROM app_users WHERE username = %s", (data.get("username"),))
    user = cur.fetchone()
    
    if user:
        import bcrypt
        if bcrypt.checkpw(data.get("password", "").encode(), user[2].encode()):
            import jwt
            token = jwt.encode({"user_id": user[0], "username": user[1]}, "secret", algorithm="HS256")
            cur.close()
            conn.close()
            return {"token": token, "user": {"id": user[0], "username": user[1]}}
    
    cur.close()
    conn.close()
    return {"detail": "Invalid credentials"}, 401

# ===== NEWS =====
@router.get("/api/news")
def get_news(limit: int = 50):
    import psycopg2
    conn = psycopg2.connect("postgresql://postgres:postgres@localhost:5432/knowledge_base")
    cur = conn.cursor()
    cur.execute("SELECT id, title, source, category, url, summary, scraped_at, sent_telegram, published_date FROM news ORDER BY scraped_at DESC LIMIT %s", (limit,))
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return [{"id": r[0], "title": r[1], "source": r[2], "category": r[3], "url": r[4], "summary": r[5], "scraped_at": str(r[6]) if r[6] else None, "sent_telegram": r[7], "published_date": str(r[8]) if r[8] else None} for r in rows]

@router.post("/api/news/scrape")
def scrape_news():
    import subprocess
    result = subprocess.run(["python3", "/root/.openclaw/workspace/scripts/news-rss.py"], capture_output=True, text=True, timeout=120)
    return {"success": True, "output": result.stdout[:500]}
