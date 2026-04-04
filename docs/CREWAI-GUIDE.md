# CrewAI - Complete Guide 2026
## Integration with Your System

> Compilado: 2026-04-03

---

## 1. ¿Qué es CrewAI?

CrewAI es un framework de **multi-agent orchestration** basado en roles. Cada agente tiene un rol específico (ej: "Researcher", "Writer") y trabajan en equipo siguiendo un proceso.

### Ecosistema

```
CrewAI ←→ LangGraph (¡Integración oficial!)
   ↓              ↓
Fácil de usar    Control granular
Prototyping      Producción
```

**¡Importante!** CrewAI y LangGraph **se pueden combinar**.

---

## 2. Conceptos Clave

### 2.1 Componentes

| Componente | Descripción |
|------------|-------------|
| **Agent** | Un rol con goal, backstory y tools |
| **Task** | Una tarea específica asignada a un agent |
| **Crew** | Un equipo de agents con proceso |
| **Process** | Cómo los agents trabajan (sequential, hierarchical) |
| **Tools** | Funciones que los agents pueden usar |

### 2.2 Procesos

```python
from crewai import Crew, Process

# Sequential - paso a paso
crew = Crew(agents=[researcher, writer], process=Process.sequential)

# Hierarchical - un manager coordina
crew = Crew(agents=[manager, researcher, writer], process=Process.hierarchical)
```

---

## 3. Ejemplo Básico

```python
from crewai import Agent, Task, Crew

# Crear agents
researcher = Agent(
    role="Researcher",
    goal="Find the latest AI news",
    backstory="You are a research expert focused on AI trends",
    tools=[search_tool, browse_tool]
)

writer = Agent(
    role="Writer",
    goal="Write engaging summaries",
    backstory="You are a tech writer who simplifies complex topics",
    tools=[]
)

# Crear tasks
research_task = Task(
    description="Research latest AI developments",
    agent=researcher
)

write_task = Task(
    description="Write a summary of the research",
    agent=writer
)

# Crear crew
crew = Crew(
    agents=[researcher, writer],
    tasks=[research_task, write_task],
    process=Process.sequential
)

# Execute
result = crew.kickoff()
```

---

## 4. Mejores Prácticas 2026

### 4.1 Diseño de Agents

```python
# ✅ Bueno - específico y con contexto
researcher = Agent(
    role="Financial Research Analyst",
    goal="Analyze spending patterns and find anomalies",
    backstory="""You are a financial analyst with 10 years of experience.
    You specialize in personal finance and budget optimization.
    You always look for patterns and anomalies in spending data.""",
    tools=[search_tool, calculator_tool],
    memory=True  # Persist memory across tasks
)

# ❌ Malo - genérico
researcher = Agent(
    role="Researcher",
    goal="Do research",
    tools=[]
)
```

### 4.2 Jerarquía Recomendada

```
Manager Agent (coordinator)
    ├── Research Agent
    ├── Analysis Agent  
    └── Execution Agent
```

### 4.3 Tool Integration

```python
from crewai.tools import Tool
from langchain_community.tools import DuckDuckGoSearchRun

# Web search tool
search_tool = DuckDuckGoSearchRun()
search = Tool(
    name="Web Search",
    func=search_tool.run,
    description="Search the web for information"
)

# Custom tool - your Qdrant vector store!
def query_knowledge(query: str) -> str:
    """Query your vector memory"""
    return query_memory_context(query)

memory_tool = Tool(
    name="Knowledge Base",
    func=query_knowledge,
    description="Query your personal knowledge base"
)
```

---

## 5. Integración con Tu Sistema

### 5.1 Stack Actual

```
✅ Qdrant (vector memory)     - Ya instalado
✅ Ollama (LLM local)         - Ya instalado  
✅ Kanban + Orchestrator       - Ya corriendo
✅ LangGraph (future)          - Instalado
🆕 CrewAI (available)          - Por instalar
```

### 5.2 Integración Perfecta

```python
# Tu sistema de memoria vectorial
from vector_memory import query_memory_context

# CrewAI tools
search_tool = DuckDuckGoSearchRun()
memory_tool = Tool(
    name="Personal Knowledge",
    func=query_memory_context,
    description="Query Monclair's personal knowledge base"
)

# Ahora los agents pueden buscar en tu memoria
researcher = Agent(
    role="Research Agent",
    goal="Research any topic thoroughly",
    backstory="You are a thorough researcher",
    tools=[search_tool, memory_tool]  # <- Usa tu Qdrant!
)
```

---

## 6. Mejores Proyectos con CrewAI

### 6.1 Projects Recomendados

| Proyecto | Descripción | Dificultad |
|---------|-------------|------------|
| **Content Creator Flow** | Genera contenido multi-platform | ⭐⭐ |
| **Lead Score Flow** | Qualifica leads con human-in-loop | ⭐⭐ |
| **Email Auto Responder** | Responde emails automáticamente | ⭐⭐ |
| **Meeting Assistant** | Procesa notas de reuniones | ⭐⭐ |
| **Marketing Strategy** | Planifica campañas de marketing | ⭐⭐⭐ |

### 6.2 Projects para Tu Sistema

```python
# Proyecto 1: Financial Research Crew
financial_crew = Crew(
    agents=[
        data_collector,      # Recoge datos de transactions
        analyst,             # Analiza patrones
        report_generator     # Genera resumen
    ],
    tasks=[
        fetch_transactions,
        analyze_spending,
        generate_report
    ],
    process=Process.sequential
)

# Proyecto 2: Research Automation Crew  
research_crew = Crew(
    agents=[
        web_searcher,        # Busca en web
        documenter,          # Guarda en Qdrant
        summarizer          # Resume para Monclair
    ],
    tasks=[...],
    process=Process.sequential
)

# Proyecto 3: Content Pipeline Crew
content_crew = Crew(
    agents=[
        researcher,         # Investiga topic
        writer,             # Escribe draft
        editor              # Revisa y mejora
    ],
    tasks=[...],
    process=Process.sequential
)
```

---

## 7. Comparación: CrewAI vs LangGraph

| Aspecto | CrewAI | LangGraph |
|--------|--------|-----------|
| **Filosofía** | Role-based agents | Graph-based workflows |
| **Curva aprendizaje** | Fácil ⭐⭐⭐⭐⭐ | Media ⭐⭐⭐ |
| **Flexibilidad** | Media ⭐⭐⭐ | Alta ⭐⭐⭐⭐⭐ |
| **Debugging** | Limited | LangSmith full |
| **Estado** | Basic | Advanced |
| **Escalabilidad** | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ |

### 7.1 Cuándo Usar Cada Uno

| Situación | Usar |
|-----------|------|
| Prototyping rápido | CrewAI |
| Multi-agent con roles claros | CrewAI |
| Workflows complejos con estado | LangGraph |
| Necesitas control granular | LangGraph |
| Producción enterprise | LangGraph |

### 7.2 Combinarlos (¡Lo mejor de ambos!)

```python
# CrewAI con LangGraph para estado avanzado
from crewai import Agent
from langgraph.graph import StateGraph

# CrewAI agents inside LangGraph workflow
graph = StateGraph(AgentState)
graph.add_node("crew_execution", crew_executor_node)
graph.add_edge(START, "crew_execution")
```

---

## 8. Instalación

```bash
pip install crewai crewai-tools
```

### 8.1 Verificar

```python
import crewai
print(crewai.__version__)
```

---

## 9. Para Tu Sistema Específicamente

### 9.1 Financial Advisor Crew

```python
financial_advisor = Crew(
    agents=[
        transaction_collector,  # Obtiene transacciones de DB
        category_analyzer,     # Analiza por categoría
        anomaly_detector,      # Detecta anomalías
        report_generator       # Genera informe
    ],
    tasks=[
        collect_month_data,
        analyze_categories,
        detect_anomalies,
        generate_insights
    ],
    process=Process.sequential,
    memory=True
)
```

### 9.2 Research Assistant Crew

```python
research_assistant = Crew(
    agents=[
        web_searcher,          # Busca en internet
        knowledge_saver,       # Guarda en Qdrant
        fact_checker,         # Verifica hechos
        summarizer            # Resume
    ],
    tasks=[...],
    process=Process.sequential
)
```

---

## 10. Recursos

- [CrewAI Docs](https://docs.crewai.com/)
- [CrewAI Examples](https://github.com/crewAIInc/crewAI-examples)
- [CrewAI ↔ LangGraph Integration](https://github.com/crewAIInc/crewAI-examples/tree/main/integrations/crewai-langgraph)
- [Best Practices Guide](https://deepwiki.com/crewAIInc/crewAI-examples/5-development-patterns-and-best-practices)

---

## 11. Recomendación

| Prioridad | Acción |
|-----------|--------|
| 🔴 Alta | Instalar `crewai` y `crewai-tools` |
| 🟡 Media | Crear primer crew de prueba |
| 🟢 Baja | Integrar con Qdrant (vector memory) |

**CrewAI + Qdrant + Ollama = stack completo y gratis** 🎉
