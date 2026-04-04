# Qdrant - Vector Database para RAG
## Análisis de Integración para mibimax-app

> Compilado: 2026-04-03

---

## 1. ¿Qué es Qdrant?

**Qdrant** es una base de datos vectorial de código abierto escrita en Rust. Guarda y busca vectores (embeddings) de manera eficiente para búsqueda semántica y aplicaciones RAG.

### Características Principales
- 🚀 **Ultra rápido** - Búsqueda de nearest neighbor en milisegundos
- 🐳 **Docker** - Un solo comando para запустить
- 🌐 **Dashboard web** - http://localhost:6333/dashboard
- 🔧 **API REST limpia** - Sin framework obligatorio
- 📊 **Metadata filtering** - Filtra por documento, fecha, tipo, etc.
- 💾 **Billones de vectores** - Escala horizontal

### Alternativas Comparadas

| Característica | Qdrant | Pinecone | Weaviate | Chroma |
|---------------|--------|----------|-----------|--------|
| Precio | Free (self-hosted) | $$$ | $ | Free |
| Setup | Docker simple | Managed only | Medium | Muy fácil |
| Performance | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐ |
| API | REST + gRPC | REST | GraphQL + REST | REST |
| Metadata filters | ✅ | ✅ | ✅ | ❌ |

---

## 2. ¿Cómo Funciona RAG?

```
Usuario pregunta →Embedding Model → Vector Question
                                            ↓
                        Qdrant (similarity search) → Top-k Chunks
                                            ↓
                        Prompt = Context + Question
                                            ↓
                        LLM (Ollama/OpenAI) → Answer
```

### Flujo:
1. **Indexar documentos** - Dividir en chunks → convertir a vectores → guardar en Qdrant
2. **Usuario pregunta** - Convertir pregunta a vector
3. **Buscar** - Encontrar chunks más similares
4. **Generar** - Enviar contexto + pregunta al LLM → respuesta basada en tus datos

---

## 3. Aplicaciones para mibimax-app

### 3.1 Chatbot de Finanzas (RAG)
**Idea:** Preguntar en lenguaje natural sobre tus finanzas.

```
Pregunta: "¿Cuánto gasté en supermercados este año?"
                                    ↓
         Qdrant busca transactions → "SUPERCOR...", "MERCADONA...", "ALDI..."
                                    ↓
         LLM resume: "Gastaste €2,450 en supermercados, un 15% más que el año pasado"
```

### 3.2 Búsqueda Semántica de Transacciones
**Idea:** Buscar por significado, no por palabras exactas.

```
"Búsqueda: 'recibos de la luz'
Resultado: Encuentra 'FACTURA ELECTRICIDAD', 'ENDESA', 'ENERGÍA' automáticamente"
```

### 3.3 Categorización Inteligente
**Idea:** En lugar de reglas manuales, el LLM categoriza basándose en contexto.

```
Nueva transacción: "AMZN MARKTPLATZ EU"
                                    ↓
         Qdrant busca patrones similares + LLM razona
                                    ↓
         → "Compras Online" (98% confidence)
```

### 3.4 Resumen Automático de Gastos
**Idea:** Resúmenes semanales/mensuales generados por IA.

```
"Grafícame un resumen de mis gastos de marzo categorizados por tipo"
                                    ↓
         LLM analiza transactions + Qdrant proporciona contexto
                                    ↓
         → Informe con insights: "Reduciste gastos en restaurantes un 30%"
```

### 3.5 Alertas y Detección de Anomalías
**Idea:** Detectar patrones extraños o gastos inusuales.

```
"Algo unusual detectado: Gastaste €500 en apuestas el mismo día que Recibiste nómina"
```

---

## 4. Stack Recomendado (Local/Gratis)

### Arquitectura
```
┌─────────────────────────────────────────────────────────┐
│                    mibimax-app                          │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐ │
│  │   Frontend   │  │   Backend     │  │   Qdrant    │ │
│  │   (Vue)      │  │   (FastAPI)   │  │   :6333     │ │
│  └──────────────┘  └──────────────┘  └──────────────┘ │
│                           │                            │
│                    ┌──────┴──────┐                     │
│                    │   Ollama     │                     │
│                    │   :11434     │                     │
│                    │ (Embeddings  │                     │
│                    │  + LLM)     │                     │
│                    └─────────────┘                     │
└─────────────────────────────────────────────────────────┘
```

### Modelos Recomendados (Gratuitos, Locales)

| Uso | Modelo | Tamaño | VRAM |
|-----|-------|--------|------|
| **Embeddings** | nomic-embed-text | 274 MB | ~1GB |
| **Chat** | llama3.2:3b | 2GB | ~4GB |
| **Chat mejor** | llama3.2:7b | 4.4GB | ~8GB |

---

## 5. Instalación (Docker)

### 5.1 Arrancar Qdrant
```bash
docker run -d \
  --name qdrant \
  -p 6333:6333 \
  -p 6334:6334 \
  -v ~/qdrant_storage:/qdrant/storage \
  qdrant/qdrant
```

**Dashboard:** http://localhost:6333/dashboard

### 5.2 Verificar
```bash
curl http://localhost:6333/collections
```

### 5.3 Instalar Cliente Python
```bash
pip install qdrant-client langchain langchain-community
```

---

## 6. Código Básico RAG

### 6.1 Crear Collection
```python
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams

client = QdrantClient("localhost", port=6333)

# Crear collection para transacciones
client.create_collection(
    collection_name="transacciones",
    vectors_config=VectorParams(size=768, distance=Distance.COSINE),
)
```

### 6.2 Indexar Transacción
```python
from langchain_community.embeddings import OllamaEmbeddings
from qdrant_client.models import PointStruct

# Embeddings con Ollama
embeddings = OllamaEmbeddings(model="nomic-embed-text")

# Indexar transacción
transaccion = {
    "id": 123,
    "fecha": "2026-03-15",
    "descripcion": "MERCADONA SUPERMERCADO",
    "monto": 45.67,
    "categoria": "Supermercado"
}

# Crear vector del texto
texto = f"{transaccion['fecha']} {transaccion['descripcion']} {transaccion['categoria']}"
vector = embeddings.embed_query(texto)

# Guardar en Qdrant
client.upsert(
    collection_name="transacciones",
    points=[
        PointStruct(
            id=transaccion["id"],
            vector=vector,
            payload=transaccion
        )
    ]
)
```

### 6.3 Buscar Similares
```python
# Buscar transacciones similares a una query
query = "¿Cuánto gasté en alimentación?"

query_vector = embeddings.embed_query(query)

results = client.search(
    collection_name="transacciones",
    query_vector=query_vector,
    limit=10,
    query_filter=None  # O filtrar por año, tipo, etc.
)

for result in results:
    print(f"{result.payload['descripcion']} - {result.payload['monto']}€ (score: {result.score})")
```

### 6.4 RAG Completo con LLM
```python
from langchain_community.llms import Ollama

llm = Ollama(model="llama3.2:3b")

# 1. Buscar contexto relevante
query_vector = embeddings.embed_query("gastos supermercado 2026")
results = client.search(collection_name="transacciones", query_vector=query_vector, limit=5)

# 2. Construir contexto
contexto = "\n".join([
    f"- {r.payload['fecha']}: {r.payload['descripcion']} - {r.payload['monto']}€"
    for r in results
])

# 3. Preguntar al LLM
pregunta = "Resumen mis gastos en supermercado este año"
prompt = f"""Contexto:
{contexto}

Pregunta: {pregunta}
Respuesta:"""

respuesta = llm.invoke(prompt)
print(respuesta)
```

---

## 7. Uso Real para mibimax-app

### 7.1 Automatizar Categorización
```python
def categorizar_inteligente(descripcion):
    """Usa RAG para categorizar basándose en transacciones similares."""
    
    # Buscar transacciones similares
    results = client.search(
        collection_name="transacciones", 
        query_vector=embeddings.embed_query(descripcion),
        limit=5
    )
    
    if not results:
        return "Otros", 0.5
    
    # Las categorías de resultados similares
    categorias = [r.payload.get('categoria') for r in results if r.payload.get('categoria')]
    
    if not categorias:
        return "Otros", 0.5
    
    # Voting
    categoria_mas_comun = max(set(categorias), key=categorias.count)
    confidence = categorias.count(categoria_mas_comun) / len(categorias)
    
    return categoria_mas_comun, confidence
```

### 7.2 Chat con tus Transacciones
```python
def chat_finanzas(pregunta):
    """Responde preguntas sobre finanzas en lenguaje natural."""
    
    # Buscar contexto
    results = client.search(
        collection_name="transacciones",
        query_vector=embeddings.embed_query(pregunta),
        limit=10
    )
    
    # Construir prompt RAG
    contexto = "\n".join([
        f"- {r.payload['fecha']} | {r.payload['descripcion']} | {r.payload['monto']}€ | {r.payload.get('categoria','')}"
        for r in results
    ])
    
    prompt = f"""Eres un asistente financiero. Basedado en las siguientes transacciones, responde la pregunta.

Transacciones:
{contexto}

Pregunta: {pregunta}

Responde de forma clara y concisa. Si no tienes suficiente información, dilo."""
    
    return llm.invoke(prompt)
```

---

## 8. Próximos Pasos Recomendados

### Fase 1: Setup Qdrant
```bash
# 1. Instalar Docker si no está
# 2. Arrancar Qdrant
docker run -d --name qdrant -p 6333:6333 -p 6334:6334 qdrant/qdrant

# 3. Verificar
curl http://localhost:6333/collections
```

### Fase 2: Indexar Datos Existentes
- Exportar transacciones de PostgreSQL
- Crear embeddings con Ollama
- Indexar en Qdrant

### Fase 3: Implementar RAG
- Categorización inteligente
- Chat de transacciones
- Resúmenes automáticos

---

## 9. Recursos

- **Web:** https://qdrant.tech
- **Docs:** https://qdrant.tech/documentation/
- **Dashboard:** http://localhost:6333/dashboard
- **GitHub:** https://github.com/qdrant/qdrant

---

## 10. Resumen

| Beneficio | Impacto |
|-----------|---------|
| Búsqueda semántica | Alto |
| Categorización IA | Alto |
| Chat con finanzas | Medio |
| Resúmenes automáticos | Medio |
| Detección anomalías | Bajo (fase posterior) |

**Recomendación:** Implementar Fase 1+2 para automatizar categorización. Esto reduciría el trabajo manual de mantener reglas.

¿Te interesa que implemente Qdrant en el servidor?
