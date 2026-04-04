@app.post("/api/finanzas/import")
def import_transactions(data: dict):
    """Import transactions from CSV with duplicate detection"""
    transactions = data.get("transactions", [])
    if not transactions:
        return {"error": "No transactions provided", "count": 0}
    
    conn = get_db()
    cur = conn.cursor()
    imported = 0
    skipped = 0
    
    try:
        for t in transactions:
            fecha = t.get("fecha", "")
            descripcion = t.get("descripcion", "")
            monto = float(t.get("monto", 0))
            tipo = t.get("tipo", "egreso" if monto < 0 else "ingreso")
            
            if not descripcion:
                continue
            
            cur.execute("""
                SELECT id FROM transacciones 
                WHERE fecha = %s AND descripcion = %s AND ABS(monto - %s) < 0.01
            """, (fecha, descripcion, monto))
            
            existing = cur.fetchone()
            
            if existing:
                skipped += 1
                continue
            
            cur.execute("""
                INSERT INTO transacciones (fecha, descripcion, monto, tipo, categoria)
                VALUES (%s, %s, %s, %s, %s)
            """, (fecha, descripcion, monto, tipo, "importado"))
            imported += 1
        
        conn.commit()
        return {"success": True, "count": imported, "skipped": skipped}
    except Exception as e:
        conn.rollback()
        return {"error": str(e), "count": 0, "skipped": 0}
    finally:
        cur.close()
        conn.close()
