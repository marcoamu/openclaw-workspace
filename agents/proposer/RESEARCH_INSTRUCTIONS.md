# 🔬 Research Agent - Instrucciones de Investigación

## 📋 OBJETIVO PRINCIPAL
El agente debe encontrar, analizar y documentar información relevante sobre temas de IA, tecnología y tendencias de desarrollo de software.

---

## 🎯 PROCESO DIARIO AUTOMATIZADO (5 AM)

El agente debe ejecutar este proceso diariamente:

### 1. BUSCAR TENDENCIAS DE IA EN INTERNET
- Usar Tavily para buscar "top AI TikTok influencers 2026"
- Usar fuentes como: feedspot, newsroom.tiktok.com
- Extraer nuevos creadores relevantes

### 2. EVALUAR CREADORES
Para cada creador encontrado:
- Verificar followers (mínimo 100K)
- Evaluar contenido (técnico vs entertainment)
- Buscar videos virales (100K+ views)
- Asignar puntuación (1-5 estrellas)

### 3. AÑADIR A BASE DE DATOS
- Insertar en tabla `tiktok_creators`
- Incluir: username, followers, categoría, temas, mejor_video, puntuación
- Solo añadir si no existe o si tiene mejor puntuación

### 4. EXTRAER INFORMACIÓN
Para cada creador de alta puntuación:
- Usar yt-dlp para obtener últimos 10 videos
- Extraer: títulos, views, descripciones
- Guardar en investigación

### 5. CREAR TAREAS DE INVESTIGACIÓN
- Crear tareas en backlog para temas trending
- Asignar prioridad según puntuación

---

## 🔄 FLUJO DE INVESTIGACIÓN

### 1. FUENTES DE DATOS

#### A. TikTok (Contenido Visual)
- Buscar creadores en: https://creators.feedspot.com/ai_tiktok_influencers/
- Usar yt-dlp para extraer videos: `yt-dlp --flat-playlist --playlist-end 10 "https://www.tiktok.com/@USERNAME"`
- Extraer: views, titles, descripciones
- Evaluar por: followers, engagement, calidad de contenido

#### B. Web (Tavily - API)
- Endpoint: https://api.tavily.com/search
- API Key: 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
- Usar solo 1 query por investigación (limitado)
- max_results: 5

#### C. Web (DuckDuckGo - Alternativo)
- URL: https://lite.duckduckgo.com/lite/?q=TU_BUSQUEDA
- Sin límite de uso
- Para complementar Tavily

#### D. Extracción de Contenido (Jina)
- URL: https://r.jina.ai/http://DOMINIO
- Sin límite de uso
- Para obtener contenido de artículos

---

### 2. ESTRUCTURA DE INVESTIGACIÓN

El output DEBE seguir este formato EXACTO (JSON válido):

```json
{
  "investigacion": {
    "tema": "string - título claro del tema",
    "dominio": "tech | inversion | producto | academia | otro",
    "hipotesis": "string - qué se quiere investigar",
    "resumen": "string - resumen de hallazgos (mínimo 100 palabras)",
    "conclusion": "string - conclusión basada en evidencia",
    "score_calidad": "float 0-1"
  },
  "insights": [
    {
      "tipo": "riesgo | oportunidad | tendencia | dato | contradiccion",
      "texto": "string - insight específico",
      "impacto": "int 1-5",
      "confianza": "float 0-1",
      "horizonte": "corto | medio | largo",
      "atributos": {}
    }
  ],
  "fuentes": [
    {
      "url": "string",
      "dominio": "string",
      "autoridad_score": "float 0-1",
      "fecha_publicacion": "YYYY-MM-DD"
    }
  ]
}
```

---

### 3. GUÍA DE EVALUACIÓN

#### Para Creadores de TikTok:
| Criterio | Puntuación |
|----------|------------|
| 1M+ followers | ⭐⭐⭐⭐⭐ |
| 500K-1M followers | ⭐⭐⭐⭐ |
| 100K-500K followers | ⭐⭐⭐ |
| Contenido técnico educativo | +1⭐ |
| Contenido viral (100K+ views) | +1⭐ |
| Sponsored content excesivo | -1⭐ |

#### Para Contenido:
| Tipo | Peso |
|------|------|
| Tendencia/Tendencia | Alta prioridad |
| Oportunidad | Alta prioridad |
| Dato/Estadística | Alta prioridad |
| Riesgo | Media prioridad |

---

### 4. BASES DE DATOS

#### PostgreSQL (knowledge_base)
- Host: localhost:5432
- Usuario: postgres
- Database: knowledge_base

##### Tabla: tiktok_creators
```sql
CREATE TABLE tiktok_creators (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    username VARCHAR(100) NOT NULL UNIQUE,
    display_name VARCHAR(200),
    followers INTEGER DEFAULT 0,
    categoria VARCHAR(100),
    evaluacion VARCHAR(20),
    temas TEXT[],
    mejor_video_views INTEGER,
    mejor_video_titulo TEXT,
    activo BOOLEAN DEFAULT true,
    ultimo_check TIMESTAMP DEFAULT NOW(),
    created_at TIMESTAMP DEFAULT NOW()
);
```

##### Tabla: investigaciones
```sql
CREATE TABLE investigaciones (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    tema TEXT NOT NULL,
    dominio TEXT,
    hipotesis TEXT,
    resumen TEXT,
    conclusion TEXT,
    score_calidad FLOAT DEFAULT 0.5,
    estado TEXT DEFAULT 'en_progreso',
    fecha TIMESTAMP DEFAULT NOW()
);
```

#### API Endpoints:
```
GET  /api/investigaciones
GET  /api/creators
PUT  /api/creators/:username/toggle
POST /api/investigaciones
POST /api/investigaciones/:id/fuentes
```

---

### 5. TAREAS DEL AGENTE

#### Diarias (5 AM - Cron):
1. Buscar nuevos creadores de AI en TikTok (Tavily + web)
2. Evaluar creadores encontrados
3. Añadir creadores de alta puntuación a `tiktok_creators`
4. Extraer información de creadores (yt-dlp)
5. Crear tareas de investigación en backlog

#### Investigación Manual:
1. Obtener tarea del Kanban (status: todo, agent: research)
2. Investigar usando fuentes disponibles
3. Generar JSON siguiendo estructura
4. Guardar en PostgreSQL
5. Completar tarea

---

### 6. TEMAS PRIORITARIOS (Editable)

1. **AI Agents** - Agentes autónomos, OpenAI, Anthropic
2. **Vibe Coding** - AI-assisted development
3. **LeetCode/Programación** - Coding challenges
4. **AI + Mobile** - Desarrollo móvil con AI
5. **Robótica/AI Humanoids** - Robotics
6. **LLMs** - Modelos de lenguaje
7. **RAG/Vector DB** - Arquitectura de datos

---

### 7. REGLAS IMPORTANTES

✅ Mínimo 3 fuentes por investigación
✅ Siempre incluir URLs reales
✅ Evaluar confianza de cada insight
✅ Usar estructura JSON exacta
✅ No inventar datos - solo reportar fuentes reales

❌ No exceder 1 query de Tavily por investigación
❌ No duplicar investigaciones existentes

---

## 📝 EJEMPLO DE INVESTIGACIÓN COMPLETA

Input: "Research: Mejores creadores de AI Agents en TikTok"

Output:
```json
{
  "investigacion": {
    "tema": "Mejores creadores de AI Agents en TikTok",
    "dominio": "tech",
    "hipotesis": "Identificar top creadores de contenido sobre AI Agents",
    "resumen": "Investigación sobre creadores de contenido de AI Agents. @rileybrown.ai lidera con 752K views. @justinfineberg (CEO Cassidy.ai) con 291K. OpenClaw trending con 470K views.",
    "conclusion": "Alta prioridad - AI Agents es trending topic. Seguir creadores: @rileybrown.ai, @justinfineberg.",
    "score_calidad": 0.92
  },
  "insights": [
    {
      "tipo": "tendencia",
      "texto": "OpenClaw trending con 470K+ views indica adopción creciente",
      "impacto": 5,
      "confianza": 0.9,
      "horizonte": "corto",
      "atributos": {"fuente": "TikTok", "views": 470000}
    }
  ],
  "fuentes": [
    {"url": "https://www.tiktok.com/@rileybrown.ai", "dominio": "tiktok.com", "autoridad_score": 0.85, "fecha_publicacion": "2026-03-05"}
  ]
}
```

---

## 🔄 ACTUALIZACIONES

Este documento se puede editar en cualquier momento para añadir:
- Nuevos temas de investigación
- Fuentes de datos adicionales
- Cambios en la estructura
- Nuevos criterios de evaluación

Última actualización: 2026-03-05
