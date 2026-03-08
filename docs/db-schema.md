# 📊 Diagrama Entidad-Relación - Research Database

## Esquema de Base de Datos

```
┌─────────────────────────────┐
│          RESEARCH           │
├─────────────────────────────┤
│ PK  id          INTEGER     │
│     fecha       TEXT    *   │
│     fuente      TEXT    *   │
│     titulo      TEXT        │
│     contenido   TEXT    *   │
│     tags        TEXT        │
│     resumen     TEXT        │
│     created_at  TEXT        │
│     topic_id    INTEGER     │
│     source_type TEXT        │
│     video_id    TEXT        │
│     channel_name TEXT       │
│     url         TEXT        │
│     relevance   INTEGER      │
└──────────────┬──────────────┘
               │
               │ FK
               ▼
┌─────────────────────────────┐
│           TOPICS           │
├─────────────────────────────┤
│ PK  id          INTEGER    │
│     name        TEXT   *   │
│     description TEXT        │
│     active     INTEGER      │
└─────────────────────────────┘

┌─────────────────────────────┐
│           SOURCES           │
├─────────────────────────────┤
│ PK  id          INTEGER    │
│     type        TEXT   *   │
│     name        TEXT   *   │
│     channel_id  TEXT        │
│     url         TEXT        │
│ FK topic_id    INTEGER     │
└─────────────────────────────┘
```

## Tablas

### 📋 RESEARCH (961 registros)
| Campo | Tipo | Descripción |
|-------|------|-------------|
| id | INTEGER | PK - Identificador único |
| fecha | TEXT | Fecha de inserción (YYYY-MM-DD) |
| fuente | TEXT | Fuente (youtube, web, etc) |
| titulo | TEXT | Título del video/artículo |
| contenido | TEXT | Descripción o transcripción |
| tags | TEXT | Etiquetas (ai, finance, etc) |
| resumen | TEXT | Resumen automático |
| created_at | TEXT | Timestamp de creación |
| topic_id | INTEGER | FK → Topics |
| source_type | TEXT | Tipo de fuente |
| video_id | TEXT | ID de YouTube |
| channel_name | TEXT | Nombre del canal |
| url | TEXT | URL del contenido |
| relevance | INTEGER | Puntuación 1-10 |

### 📂 TOPICS
| Campo | Tipo | Descripción |
|-------|------|-------------|
| id | INTEGER | PK |
| name | TEXT | Nombre del topic |
| description | TEXT | Descripción |
| active | INTEGER | Activo (1/0) |

### 📡 SOURCES
| Campo | Tipo | Descripción |
|-------|------|-------------|
| id | INTEGER | PK |
| type | TEXT | Tipo (youtube, web) |
| name | TEXT | Nombre |
| channel_id | TEXT | ID del canal |
| url | TEXT | URL |
| topic_id | INTEGER | FK → Topics |

## Índices
- `idx_fecha` - Búsqueda por fecha
- `idx_fuente` - Búsqueda por fuente
- `idx_topics` - Búsqueda por topic
