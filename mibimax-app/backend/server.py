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
    cur.execute("SELECT username, display_name, followers, puntuacion FROM tiktok_creators ORDER BY puntuacion DESC")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return [{"name": r[0], "display": r[1], "followers": r[2], "score": r[3]} for r in rows]

@app.post("/api/creators/tiktok")
def add_tiktok(c: Creator):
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
    cur.execute("SELECT channel_name, subscribers, puntuacion FROM youtube_creators ORDER BY puntuacion DESC")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return [{"name": r[0], "followers": r[1], "score": r[2]} for r in rows]

@app.post("/api/creators/youtube")
def add_youtube(c: Creator):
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
    cur.execute("SELECT username, display_name, seguidores, puntuacion FROM linkedin_creators ORDER BY puntuacion DESC")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return [{"name": r[0], "display": r[1], "followers": r[2], "score": r[3]} for r in rows]

@app.post("/api/creators/linkedin")
def add_linkedin(c: Creator):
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

@app.get("/health")
def health():
    return {"status": "ok"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
