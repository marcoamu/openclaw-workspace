"""News API Server"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import psycopg2
import os

app = FastAPI()

# Better CORS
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

@app.get("/api/news")
def get_news(limit: int = 50):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        SELECT id, title, source, category, url, summary, scraped_at, sent_telegram, published_date
        FROM news 
        ORDER BY scraped_at DESC, category
        LIMIT %s
    """, (limit,))
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return [{"id": r[0], "title": r[1], "source": r[2], "category": r[3], "url": r[4], "summary": r[5], "scraped_at": str(r[6]) if r[6] else None, "sent_telegram": r[7], "published_date": str(r[8]) if r[8] else None} for r in rows]

@app.post("/api/news/scrape")
def scrape_news():
    import subprocess
    result = subprocess.run(
        ["python3", "/root/.openclaw/workspace/scripts/news-scraper.py"],
        capture_output=True, text=True, timeout=120
    )
    return {"success": True, "output": result.stdout[:500]}

@app.post("/api/news/{news_id}/telegram")
def send_to_telegram(news_id: int):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("UPDATE news SET sent_telegram = TRUE WHERE id = %s", (news_id,))
    conn.commit()
    cur.close()
    conn.close()
    return {"success": True}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
