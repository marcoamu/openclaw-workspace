# MiMultiMax - Nueva Arquitectura

## Puertos

| Puerto | Servicio |
|--------|----------|
| 3000 | Vue.js Frontend (Nuevo) |
| 4000 | HTML Static (Antiguo) |
| 8000 | FastAPI Backend (Python) |

## Migración

### Vistas Creadas
- ✅ Home (Dashboard)
- ✅ Finanzas 
- ✅ Content (TikTok/YouTube)
- ✅ Agents (Agentes especializados)
- ✅ Research

### Backend API (FastAPI)
- ✅ /api/agents/run
- ✅ /api/finanzas/summary
- ✅ /api/finanzas/transacciones
- ✅ /api/content

## Ejecutar

```bash
# Backend
cd backend && python3 main.py

# Frontend  
cd frontend && npm run dev
```
