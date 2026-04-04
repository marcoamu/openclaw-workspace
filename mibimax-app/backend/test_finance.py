from fastapi import FastAPI
import psycopg2

app = FastAPI()

def get_db():
    return psycopg2.connect(host="localhost", port=5432, user="postgres", password="postgres", database="knowledge_base")

@app.get("/api/finanzas/stats")
def get_finance_stats():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT COALESCE(SUM(monto), 0) FROM transacciones WHERE monto > 0")
    income = cur.fetchone()[0] or 0
    cur.execute("SELECT COALESCE(SUM(monto), 0) FROM transacciones WHERE monto < 0")
    expense = cur.fetchone()[0] or 0
    cur.close()
    conn.close()
    return {"ingresos": float(income), "gastos": float(abs(expense))}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
