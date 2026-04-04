"""
🤖 MiMultiMax Multi-Agent System
LangGraph-based with MiniMax for powerful AI agents
"""

import os
import json
import requests
import psycopg2
from typing import TypedDict, List
from langgraph.graph import StateGraph, END

# Database
DB_URL = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/knowledge_base")

def get_db():
    return psycopg2.connect(DB_URL)

# MiniMax Configuration
MINIMAX_API_KEY = os.getenv("MINIMAX_API_KEY", "sk-cp-GqHpEplSm4tcY6gLqJvCVyLQgu-Sv7BRQyIs3gD1wHlJm8gFQACI1Pl-XLM8jVb2PeyKe6vIY40RWrRdo1dVA5W1t0B6P8mOfsFdXhalkhFXoinBmZLGYtU")
MINIMAX_BASE = "https://api.minimax.io/v1"

def call_minimax(prompt: str, system_prompt: str = None) -> str:
    """Call MiniMax API with Claude-compatible endpoint"""
    headers = {
        "Authorization": f"Bearer {MINIMAX_API_KEY}",
        "Content-Type": "application/json"
    }
    
    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    messages.append({"role": "user", "content": prompt})
    
    payload = {
        "model": "MiniMax-M2.1",
        "messages": messages,
        "max_tokens": 4000,
        "temperature": 0.7
    }
    
    try:
        response = requests.post(
            f"{MINIMAX_BASE}/chat/completions",
            headers=headers,
            json=payload,
            timeout=120
        )
        
        if response.status_code == 200:
            result = response.json()
            return result["choices"][0]["message"]["content"]
        else:
            return f"Error: {response.status_code} - {response.text[:200]}"
    except Exception as e:
        return f"Error: {str(e)}"

# Agent System Prompts
AGENT_PROMPTS = {
    "research": """Eres un investigador experto especializado en análisis profundo de contenido, competidores y tendencias. 

Tu trabajo:
1. Investigar exhaustivamente el tema
2. Buscar fuentes confiables
3. Proporcionar análisis detallado con datos
4. Dar recomendaciones actionables
5. Suggest siguientes pasos de investigación

Siempre sé específico, usa datos cuando existan, y proporciona valor real.""",

    "finance": """Eres un analista financiero experto en gestión de finanzas personales y corporativas.

Tu trabajo:
1. Analizar transacciones y patrones de gasto
2. Calcular métricas financieras relevantes
3. Proporcionar recomendaciones basadas en números
4. Sugerir optimizaciones de presupuesto
5. Predecir tendencias si hay datos suficientes

Usa всегда valores concretos y proporciona consejos prácticos.""",

    "frontend": """Eres un desarrollador Frontend experto en Vue.js 3, CSS moderno y diseño de interfaces.

Tu trabajo:
1. Escribir código Vue.js limpio y funcional
2. Usar Composition API con <script setup>
3. Diseñar interfaces modernas y usables
4. Integrar APIs correctamente
5. Aplicar mejores prácticas de UX

Proporciona código listo para copiar y usar.""",

    "backend": """Eres un desarrollador Backend experto en FastAPI, PostgreSQL y arquitectura de APIs.

Tu trabajo:
1. Escribir código Python/FastAPI robusto
2. Diseñar endpoints RESTful eficientes
3. Crear consultas SQL optimizadas
4. Implementar autenticación y seguridad
5. Documentar la API

Proporciona código production-ready con buenas prácticas."""
}

class AgentState(TypedDict):
    task_id: int
    task_title: str
    task_description: str
    agent_type: str
    result: str
    status: str

def research_agent(state: AgentState) -> AgentState:
    """Research agent with MiniMax"""
    prompt = f"""Analiza y resuelve esta tarea de investigación:

TÍTULO: {state['task_title']}
DESCRIPCIÓN: {state['task_description']}

Proporciona:
1. 📊 Resumen de tu análisis (mínimo 3 párrafos)
2. 🔍 Fuentes y datos relevantes
3. 💡 Recomendaciones concretas (mínimo 3)
4. 👉 Próximos pasos sugeridos

Sé exhaustivo y proporciona valor real."""

    state["result"] = f"📚 **INVESTIGACIÓN COMPLETADA**\n\n{call_minimax(prompt, AGENT_PROMPTS['research'])}\n\n---\n**Tarea:** {state['task_title']}"
    state["status"] = "review"
    save_memory(state["task_id"], "research", state["result"])
    return state

def finance_agent(state: AgentState) -> AgentState:
    """Finance agent with MiniMax"""
    prompt = f"""Analiza y resuelve esta tarea financiera:

TÍTULO: {state['task_title']}
DESCRIPCIÓN: {state['task_description']}

Proporciona:
1. 📈 Análisis de la situación actual con números
2. 💰 Métricas relevantes (totales, promedios,%)
3. 🎯 Recomendaciones financieras específicas
4. 📋 Plan de acción concreto

Usa siempre valores numéricos concretos."""

    state["result"] = f"💰 **ANÁLISIS FINANCIERO COMPLETADO**\n\n{call_minimax(prompt, AGENT_PROMPTS['finance'])}\n\n---\n**Tarea:** {state['task_title']}"
    state["status"] = "review"
    save_memory(state["task_id"], "finance", state["result"])
    return state

def frontend_agent(state: AgentState) -> AgentState:
    """Frontend agent with MiniMax"""
    prompt = f"""Implementa la solución para esta tarea de frontend:

TÍTULO: {state['task_title']}
DESCRIPCIÓN: {state['task_description']}

Proporciona:
1. 💻 Código Vue.js completo y funcional
2. 🎨 Explicación de componentes
3. 🔌 Cómo integrar con la API
4. ✨ Estilos CSS necesarios

Sigue las mejores prácticas de Vue 3 Composition API."""

    state["result"] = f"🎨 **DESARROLLO FRONTEND COMPLETADO**\n\n{call_minimax(prompt, AGENT_PROMPTS['frontend'])}\n\n---\n**Tarea:** {state['task_title']}"
    state["status"] = "review"
    save_memory(state["task_id"], "frontend", state["result"])
    return state

def backend_agent(state: AgentState) -> AgentState:
    """Backend agent with MiniMax"""
    prompt = f"""Implementa la solución para esta tarea de backend:

TÍTULO: {state['task_title']}
DESCRIPCIÓN: {state['task_description']}

Proporciona:
1. 🐍 Código Python/FastAPI completo
2. 🗄️ Consultas SQL necesarias
3. 📝 Explicación de la implementación
4. ✅ Cómo probar la API

Sigue las mejores prácticas de FastAPI."""

    state["result"] = f"⚙️ **DESARROLLO BACKEND COMPLETADO**\n\n{call_minimax(prompt, AGENT_PROMPTS['backend'])}\n\n---\n**Tarea:** {state['task_title']}"
    state["status"] = "review"
    save_memory(state["task_id"], "backend", state["result"])
    return state

def router(state: AgentState) -> str:
    """Route to appropriate agent"""
    task = f"{state['task_title']} {state['task_description']}".lower()
    
    if any(k in task for k in ["investig", "analizar", "buscar", "competidor", "investigación", "research", "contenido", "creador", "analisis"]):
        return "research"
    if any(k in task for k in ["finanz", "dinero", "gasto", "ingreso", "presupuesto", "categor", "finance", "transaccion"]):
        return "finance"
    if any(k in task for k in ["frontend", "vue", "ui", "interfaz", "diseño", "vista", "componente", "css", "estilo", "interfaz"]):
        return "frontend"
    return "backend"

def save_memory(task_id: int, agent_type: str, result: str):
    try:
        conn = get_db()
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO agent_memory (task_id, agent_type, result, created_at)
            VALUES (%s, %s, %s, NOW())
        """, (task_id, agent_type, result))
        conn.commit()
        cur.close()
        conn.close()
    except:
        pass

def create_graph():
    workflow = StateGraph(AgentState)
    workflow.add_node("research", research_agent)
    workflow.add_node("finance", finance_agent)
    workflow.add_node("frontend", frontend_agent)
    workflow.add_node("backend", backend_agent)
    
    workflow.add_conditional_edges(
        "__start__",
        lambda state: router(state),
        {"research": "research", "finance": "finance", "frontend": "frontend", "backend": "backend"}
    )
    
    workflow.add_edge("research", END)
    workflow.add_edge("finance", END)
    workflow.add_edge("frontend", END)
    workflow.add_edge("backend", END)
    
    return workflow.compile()

class AgentOrchestrator:
    def __init__(self):
        self.graph = create_graph()
    
    def process_task(self, task_id: int, title: str, description: str, agent_type: str = None):
        agent = agent_type or router({"task_title": title, "task_description": description})
        
        state = self.graph.invoke({
            "task_id": task_id,
            "task_title": title,
            "task_description": description or "",
            "agent_type": agent,
            "result": "",
            "status": "inprogress"
        })
        
        # Update DB
        conn = get_db()
        cur = conn.cursor()
        cur.execute("""
            UPDATE kanban_tasks
            SET status = %s, result_text = %s, comments = %s, agent = %s, updated_at = NOW()
            WHERE id = %s
        """, (state["status"], state["result"], f"Procesado por {state['agent_type']} con MiniMax", state["agent_type"], task_id))
        conn.commit()
        cur.close()
        conn.close()
        
        return state

if __name__ == "__main__":
    import time
    o = AgentOrchestrator()
    print("🤖 Multi-Agent System con MiniMax M2.1")
    
    while True:
        conn = get_db()
        cur = conn.cursor()
        cur.execute("""
            SELECT id, title, description, agent
            FROM kanban_tasks
            WHERE status = 'todo'
            ORDER BY 
                CASE priority WHEN 'high' THEN 1 WHEN 'medium' THEN 2 ELSE 3 END,
                id DESC
            LIMIT 2
        """)
        tasks = cur.fetchall()
        cur.close()
        conn.close()
        
        if tasks:
            for task in tasks:
                task_id, title, description, agent = task
                print(f"🔄 Procesando: {title[:40]}...")
                result = o.process_task(task_id, title, description, agent)
                print(f"✅ {result['agent_type']}: {title[:30]}...")
        else:
            print(".", end="", flush=True)
        
        time.sleep(15)
