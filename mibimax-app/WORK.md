# WORK.md - Mibimax App - Cambios y Decisiones

> Fecha: 2026-04-02
> Última actualización: 2026-04-02 20:48 UTC

---

## 📌 PROBLEMAS RESUELTOS

### 1. Importación CSV - Formato de Fecha
**Problema:** El banco usa formato DD/MM/YYYY, PostgreSQL espera YYYY-MM-DD.

**Solución:** Añadir función `parse_fecha()` en el backend que convierte DD/MM/YYYY → YYYY-MM-DD.

```python
def parse_fecha(f):
    if f and "/" in f:
        parts = f.split("/")
        if len(parts) == 3:
            return f"{parts[2]}-{parts[1]}-{parts[0]}"
    return f
```

**Ubicación:** `backend/server.py` - línea ~1676

---

### 2. Importación CSV - Números Negativos
**Problema:** Los gastos con signo negativo (-50) se guardaban como positivos porque `Math.abs()` eliminaba el signo.

**Decisión:** Guardar SIEMPRE valores positivos. El campo `tipo` ("egreso"/"ingreso") indica el tipo de transacción. El color rojo/verde indica visualmente.

**Función JS:** `parseEuropeanNumber()` en `frontend/src/views/ImportCSV.vue`
- Detecta negativo por `-` o paréntesis `(`
- Usa `Math.abs()` para obtener el valor
- El tipo se determina por `monto < 0 ? 'egreso' : 'ingreso'`

---

### 3. Importación CSV - Categoría por Defecto
**Problema:** Las transacciones importadas se marcaban con `categoria = 'importado'`, lo cual no permitía aplicar reglas de categorización.

**Decisión:** Usar `categoria = 'Otros'` para transacciones importadas sin categorizar. Así aparecen en la sección "Sin categorizar" y se les pueden aplicar reglas.

**Ubicación:** `backend/server.py` - línea ~1708

---

### 4. Parser de CSV - Auto-detección de Columnas
**Problema:** El parser automático fallaba con diferentes formatos de CSV del banco.

**Formato del banco:** `#;FECHA;DESCRIPCION;IMPORTE;TIPO`

**Solución:** Detección específica:
```javascript
if (header.includes('#') || cols.length === 5) {
  dateIdx = 1; descIdx = 2; amountIdx = 3;
}
```

---

### 5. Proxy Vite no Configurado
**Problema:** `/api` no redirigía a `localhost:8000`, causando 404.

**Solución:** Añadir en `vite.config.js`:
```js
proxy: {
  '/api': {
    target: 'http://localhost:8000',
    changeOrigin: true,
  }
}
```

---

### 6. Filtro de Año en Transacciones
**Problema:** El filtro de año no funcionaba porque no se enviaba al API.

**Solución:** El frontend ahora envía el año en la query string:
```
/api/finanzas/transacciones?year=2025&limit=200
```

---

### 7. Función `renderMesCharts` No Existía
**Problema:** La función `renderMesCharts` se usaba pero no estaba definida, causando error Vue.

**Solución:** Añadir ambas funciones al archivo `Finanzas.vue`:
- `renderMainCharts()` - para vista general
- `renderMesCharts()` - para vista por mes

---

### 8. Reglas de Categorización No Aplicaban a "importado"
**Problema:** Las reglas solo aplicaban a `categoria IS NULL OR categoria = '' OR categoria = 'Otros'`, no a `categoria = 'importado'`.

**Solución:** Incluir `'importado'` en la condición (antes de cambiar a 'Otros'):
```sql
WHERE (categoria IS NULL OR categoria = '' OR categoria IN ('Otros', 'importado'))
```

---

## 📌 DECISIONES IMPORTANTES

### Formato de Importes
- **Siempre positivos** en la BD
- `tipo`: "egreso" (gasto) o "ingreso"
- Visualización: verde para ingresos, rojo para gastos

### Categorías de Transacciones Importadas
- Usar `Otros` en lugar de `importado`
- Permite aplicar reglas existentes

### Limpieza de Datos
- Los registros con `categoria = 'Comunidad propietarios'` deben marcarse como `Otros` (no son gastos de comunidad, son otros RCBO)

---

## 📌 INFRAESTRUCTURA

| Servicio | Puerto | Comando |
|----------|--------|---------|
| Backend | 8000 | `cd backend && python3 server.py` |
| Frontend | 3000 | `npm run dev` |
| PostgreSQL | 5432 | DB: knowledge_base, User: postgres, Pass: postgres |

### Reiniciar Backend
```bash
pkill -f uvicorn; pkill -f "python.*server"
cd /root/.openclaw/workspace/mibimax-app/backend
rm -rf __pycache__
python3 server.py &
```

---

## 📌 ARCHIVOS CLAVE

- **Backend:** `backend/server.py`
- **Frontend:** `frontend/src/views/Finanzas.vue`
- **Import CSV:** `frontend/src/views/ImportCSV.vue`
- **Vite Config:** `frontend/vite.config.js`

---

## 📌 ISSUES CONOCIDOS

1. El backend a veces no reinicia correctamente - puede que quede un proceso huérfano. Solución: `pkill -9 -f python` antes de reiniciar.

2. El archivo `server.py` se ha truncado varias veces durante ediciones. Mantener backup en `server.py.bak`.

3. El CSV puede tener filas duplicadas. El import tiene detección de duplicados pero no los elimina automáticamente en la vista "Por Mes".

---

## Actualización 2026-04-02

### Nuevos endpoints añadidos
- `PUT /api/finanzas/transacciones/{tx_id}/categoria` - Actualizar categoría
- `POST /api/finanzas/aplicar-reglas-todas` - Aplicar todas las reglas

### Estructura de memoria
Ahora la memoria está en `/root/.openclaw/workspace/memory/`:
- INDEX.md - Índice central
- monclair.md - Usuario
- projects.md - Proyectos  
- system.md - Infraestructura
- YYYY-MM-DD.md - Sesiones diarias

---

## Vector Memory System (2026-04-03)

### Script
`/root/.openclaw/workspace/scripts/vector_memory.py`

### Comandos
```bash
python3 vector_memory.py index    # Reindex todo (memory + docs + obsidian)
python3 vector_memory.py search <query>  # Buscar semánticamente
python3 vector_memory.py stats    # Ver stats
```

### Fuentes Indexadas
- `/root/.openclaw/workspace/memory/` - Memorias personales
- `/root/.openclaw/workspace/docs/` - Documentación
- `/root/.obsidian/` - Vault de Obsidian

### Uso en Código
```python
from vector_memory import query_memory_context, add_memory

# Buscar contexto relevante
context = query_memory_context("tu pregunta", limit=3)

# Añadir nuevo recuerdo
add_memory("Texto del recuerdo", category="nota", title="Mi nota")
```

### Qdrant Dashboard
http://localhost:6333/dashboard

### Documentos Indexados
- 25 memorias personales
- 7 documentos técnicos
- 18 notas de Obsidian
- **Total: 50 documentos**

---

## MiniMax Integration (2026-04-03)

### Modelos Disponibles
- **MiniMax M2.7** - Más inteligente, ya configurado
- **Ollama local** - Gratis, sin internet

### Configuración
```python
# MiniMax (OpenAI-compatible)
from langchain_openai import ChatOpenAI
llm = ChatOpenAI(
    model="minimax/MiniMax-M2.7",
    api_key=os.environ["MINIMAX_API_KEY"],
    base_url="https://api.minimax.io/v1"
)

# Ollama (local)
from langchain_ollama import ChatOllama
llm = ChatOllama(model="llama3.2:7b")
```

### CrewAI + MiniMax
```bash
pip install crewai crewai-tools
```

### Beneficios
- Reasoning más avanzado
- Mejor comprensión de contexto
- Agents más inteligentes

---

## MiniMax API Configuration (2026-04-03)

### API Details
- **Base URL:** https://api.minimax.io/anthropic (Anthropic-compatible)
- **Model:** MiniMax-M2.7
- **Context:** 200K tokens
- **Reasoning:** Enabled

### Para usar con CrewAI
```bash
# Set API key
export MINIMAX_API_KEY="tu-api-key"

# Run agent
cd /root/.openclaw/workspace
source venv_crewai/bin/activate
python3 scripts/minimax_agents.py
```

### Scripts Disponibles
- `scripts/minimax_agents.py` - CrewAI agents con MiniMax
- `scripts/vector_memory.py` - Memoria vectorial Qdrant

### Nota
El API key de MiniMax está configurado en OpenClaw pero no es accesible directamente. Necesitas obtenerlo del dashboard de MiniMax.
