#!/usr/bin/env python3
"""
Simple Multi-Agent System con LangGraph
Ejemplo básico de agentes que trabajan en equipo
"""

from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, START, END
from typing import TypedDict, Annotated
import operator

# Config
class TeamState(TypedDict):
    task: str
    research: str
    code: str
    review: str

# Usar Ollama
llm = ChatOpenAI(
    base_url="http://localhost:11434/v1",
    model="llama3.2:1b",
    api_key="ollama"
)

# Agente 1: Research
def research_agent(state: TeamState):
    """Investiga el tema"""
    task = state["task"]
    response = llm.invoke(f"Research about: {task}. Give me key points and sources.")
    return {"research": response.content}

# Agente 2: Code  
def code_agent(state: TeamState):
    """Escribe código basado en la investigación"""
    research = state["research"]
    response = llm.invoke(f"Based on this research: {research[:500]}. Write a simple Python script.")
    return {"code": response.content}

# Agente 3: Review
def review_agent(state: TeamState):
    """Revisa el código"""
    code = state["code"]
    response = llm.invoke(f"Review this code and suggest improvements: {code[:500]}")
    return {"review": response.content}

# Crear el grafo
workflow = StateGraph(TeamState)

# Añadir nodos
workflow.add_node("research", research_agent)
workflow.add_node("code", code_agent)
workflow.add_node("review", review_agent)

# Crear flujo
workflow.add_edge(START, "research")
workflow.add_edge("research", "code")
workflow.add_edge("code", "review")
workflow.add_edge("review", END)

# Compilar
app = workflow.compile()

print("✅ Multi-Agent Team creado!")
print("\nEjemplo de uso:")
print("""
from multi_agent import app

result = app.invoke({
    "task": "Create a web scraper",
    "research": "",
    "code": "",
    "review": ""
})

print(result["research"])
print(result["code"])  
print(result["review"])
""")
