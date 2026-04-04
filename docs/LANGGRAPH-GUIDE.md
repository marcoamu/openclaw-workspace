# LangGraph - Complete Guide 2026
## Best Practices, Patterns & Interesting Projects

> Compilado: 2026-04-03

---

## 1. ¿Qué es LangGraph?

LangGraph es un framework para construir **sistemas multi-agente stateful** con workflows complejos, colaboración entre agentes y gestión de memoria.

### Ecosistema

```
LangChain → LangGraph → LangSmith → LangGraph Platform
   |            |           |              |
 Componentes   Core       Observability  Deployment
```

**LangChain v1.0** ahora construye todos los agents encima de LangGraph.

---

## 2. Arquitectura Multi-Agent

### 2.1 Patrones Principales

| Patrón | Descripción | Cuándo Usar |
|--------|-------------|-------------|
| **Hierarchical** | Un agent coordina sub-agents | Tareas complejas divididas |
| **Fractal Triad** | Agentes especializados que escalan | Enterprise, múltiples dominios |
| **Message Bus** | Comunicación vía estado compartido | Modularidad y traceability |
| **Fan-out/Map-reduce** | Paralelizar tareas | Procesamiento masivo |

### 2.2 Comunicación entre Agentes

**Dos estilos:**
1. **Direct calling** - Agentes se llaman directamente (acoplado)
2. **Shared state via message bus** - Comunicarse через estado compartido (mejor para producción)

```python
# Patrón Message Bus (más robusto)
from pydantic import BaseModel

class AgentMessage(BaseModel):
    from_agent: str
    to_agent: str | None  # None = broadcast
    content: str
    metadata: dict
```

### 2.3 Agentes Especializados por Dominio

| Dominio | Agentes |
|---------|---------|
| **Finanzas** | Research → Analysis → Report → Alert |
| **Customer Service** | Intake → Classify → Route → Resolve |
| **Research** | Crawl → Extract → Synthesize → Cite |
| **Coding** | Plan → Implement → Test → Review |

---

## 3. Patrones de Producción

### 3.1 Flujos Básicos

```python
from langgraph.graph import StateGraph, END

class AgentState(TypedDict):
    messages: list
    current_agent: str
    task_result: any

# Nodo: research agent
def research_node(state: AgentState):
    result = research_agent(state["messages"])
    return {"messages": [result], "current_agent": "analyst"}

# Nodo: analyst agent  
def analyst_node(state: AgentState):
    result = analyst_agent(state["messages"])
    return {"messages": [result], "current_agent": "report"}

# Conditional routing
def should_continue(state: AgentState) -> str:
    if needs_more_research(state):
        return "research"
    return END

# Build graph
graph = StateGraph(AgentState)
graph.add_node("research", research_node)
graph.add_node("analyst", analyst_node)
graph.add_node("report", report_node)

graph.add_edge("research", "analyst")
graph.add_conditional_edges("analyst", should_continue)

app = graph.compile()
```

### 3.2 Patrón: Human-in-the-Loop

```python
def human_review_node(state: AgentState):
    user_input = get_user_input(state["pending_approval"])
    return {"user_approval": user_input}

def should_escalate(state: AgentState) -> str:
    if not state.get("user_approval"):
        return "human_review"
    return "execute"
```

### 3.3 Patrón: RAG + Memory

```python
def ragRetrieval(state: AgentState):
    query = state["messages"][-1].content
    docs = vectorstore.similarity_search(query, k=5)
    return {"context": docs}

def llmWithContext(state: AgentState):
    context = state["context"]
    prompt = f"Based on: {context}\n\nQuestion: {state['messages'][-1]}"
    return {"messages": [llm.invoke(prompt)]}
```

---

## 4. Mejores Prácticas 2026

### 4.1 Diseño de Estados

```python
class AgentState(TypedDict, total=False):
    # Required fields
    messages: Annotated[list, add_messages]
    
    # Optional - define clearly
    user_id: str | None
    session_id: str | None
    
    # Shared memory across agents
    shared_context: dict
    
    # Agent-specific
    current_agent: str
    task_queue: list[str]
    
    # Metadata
    metadata: dict  # Para tracing y debugging
```

### 4.2 Manejo de Errores

```python
from langgraph.errors import NodeInterrupt

def safe_node(state: AgentState):
    try:
        return process(state)
    except ValidationError as e:
        # Retry with correction
        return {"error": str(e), "needs_human_review": True}
    except RateLimitError:
        # Backoff and retry
        raise NodeInterrupt("Rate limited, will retry")
```

### 4.3 Conditional Edges

```python
def route_based_on_confidence(state: AgentState) -> Literal["accept", "human_review", "refine"]:
    confidence = state["result"]["confidence"]
    if confidence > 0.9:
        return "accept"
    elif confidence > 0.7:
        return "refine"
    else:
        return "human_review"

graph.add_conditional_edges(
    "llm_node",
    route_based_on_confidence,
    {
        "accept": "save_result",
        "human_review": "human_node", 
        "refine": "refine_node"
    }
)
```

### 4.4 Persistencia

```python
from langgraph.checkpoint.sqlite import SqliteSaver

# Checkpointing para persistencia
checkpointer = SqliteSaver.from_conn_string(":memory:")

app = graph.compile(checkpointer=checkpointer)

# Resume from checkpoint
config = {"configurable": {"thread_id": "session-123"}}
result = app.invoke({"messages": []}, config=config)
```

---

## 5. Comparación Frameworks

| Aspecto | LangGraph | CrewAI | AutoGen |
|---------|-----------|--------|---------|
| **Tipo** | Graph-based | Role-based | Conversation-based |
| **Estado** | Built-in | Manual | Manual |
| **Debugger** | LangSmith | Limited | Limited |
| **Escalabilidad** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐⭐ |
| **Curva aprendizaje** | ⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ |
| **Producción** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐ |
| **Multi-agent** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐ |

**Recommendation:**
- **Prototyping rápido** → CrewAI (más fácil)
- **Producción complejo** → LangGraph (más control)
- **AutoGen** → Si necesitas conversación pura entre agentes

---

## 6. Proyectos Interesantes (GitHub)

### 6.1 Enterprise/Large Scale

| Proyecto | Descripción | Stars |
|---------|-------------|-------|
| [LinkedIn's Agent Framework](https://github.com/linkedin) | Production multi-agent | - |
| [Uber's AI Stack](https://github.com/uber) | Rides/delivery agents | - |
| [GitLab's DUO](https://gitlab.com) | Code assistance | - |

### 6.2 Community Projects

| Categoría | Proyectos |
|-----------|-----------|
| **RAG** | LangChain + Qdrant, Chroma, Pinecone integrations |
| **Research** | Research agents, paper analysis |
| **Finance** | Trading bots, fraud detection, portfolio analysis |
| **Customer Service** | Ticket routing, response generation |
| **Coding** | Code review, PR analysis, test generation |

### 6.3 Templates & Starters

```python
# Plantilla básica LangGraph
from langgraph.graph import StateGraph, START, END

graph = StateGraph(AgentState)
graph.add_node("agent", agent_node)
graph.add_edge(START, "agent")
graph.add_edge("agent", END)
app = graph.compile()
```

**Repositorios útiles:**
- `von-development/awesome-LangGraph` - Índice completo
- `langchain-ai/ LangGraph` - Repo oficial
- `langchain-ai/langgraph-agents` - Pre-built agents

---

## 7. Integración con Herramientas

### 7.1 Tool Calling

```python
from langchain.tools import tool

@tool
def search_web(query: str) -> str:
    """Search the web for information."""
    return search(query)

@tool  
def query_vector_db(query: str) -> list:
    """Query the vector database."""
    return vectorstore.similarity_search(query, k=5)

tools = [search_web, query_vector_db]
```

### 7.2 Memory Systems

```python
# Short-term: messages in state
# Long-term: vector store + checkpointing

class PersistentMemory:
    def __init__(self, vectorstore):
        self.vectorstore = vectorstore
    
    def add_memory(self, content: str):
        self.vectorstore.add_texts([content])
    
    def retrieve(self, query: str, k=5) -> list:
        return self.vectorstore.similarity_search(query, k=k)
```

### 7.3 Monitoring (LangSmith)

```bash
export LANGCHAIN_TRACING_V2=true
export LANGCHAIN_API_KEY=your-key
export LANGCHAIN_PROJECT="production-agent"

# Automatic tracing
app = graph.compile()
```

---

## 8. Casos de Uso para mibimax-app

### 8.1 Agente de Finanzas Personal

```
User: "Resumen mis gastos de marzo"
        ↓
Research Agent → Consulta DB transactions
        ↓
Analysis Agent → Categoriza y analiza patrones
        ↓  
Report Agent → Genera resumen en español
        ↓
Response → {"summary": "Gastaste €X en Y categorías..."}
```

### 8.2 Agente de Trading

```
Monitor → Recoge datos Alpaca API
        ↓
Analysis → Evalúa señales, tendencias
        ↓  
Risk Assessment → Verifica límites
        ↓
Execution → Ejecuta trade (con human-in-loop)
        ↓
Logging → Guarda todo en DB
```

### 8.3 Agente de Research

```
User Query → "Investigá tendencias AI 2026"
        ↓
Web Search Agent → Busca en Tavily/DDG
        ↓  
Document Analysis → Extrae insights
        ↓
Synthesis → Resume y cita fuentes
        ↓
Save to Obsidian → Guarda nota
```

---

## 9. Próximos Pasos Recomendados

### Fase 1: Setup
```bash
pip install langgraph langchain langchain-community
```

### Fase 2: Implementar Agente Simple
1. Crear grafo con 2-3 nodos
2. Añadir checkpointing
3. Integrar con Qdrant (ya tenemos!)

### Fase 3: Production
1. Añadir LangSmith para tracing
2. Implementar human-in-the-loop
3. Multi-agent orchestration

---

## 10. Recursos

- [Awesome LangGraph](https://github.com/von-development/awesome-LangGraph)
- [LangGraph Docs](https://langchain-ai.github.io/langgraph/)
- [Production Best Practices](https://langchain-tutorials.github.io/langgraph-production-best-practices-2026/)
- [Multi-Agent Patterns](https://medium.com/@timarkanta.sharma/architecting-multi-agent-systems-with-langgraph)
- [Stanford CS224G Lectures](https://web.stanford.edu/class/cs224g)

---

## Resumen

| Qué | Por qué |
|-----|---------|
| **LangGraph** | Mejor control, debugging, escalabilidad |
| **State persistence** | Checkpointing + vector store |
| **Multi-agent** | Separar por dominio (research, analysis, etc) |
| **Human-in-loop** | Para decisiones críticas |
| **LangSmith** | Observability en producción |

**Recomendación para Monclair:** Usar LangGraph + Qdrant (ya instalado) para construir agentes de investigación y análisis de finanzas.
