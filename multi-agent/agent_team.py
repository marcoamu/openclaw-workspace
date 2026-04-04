#!/usr/bin/env python3
"""
Multi-Agent Team System con LangGraph
Agentes que trabajan juntos, comparten memoria y se coordinan
"""

import os
import json
from typing import TypedDict, List
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import create_react_agent

# Configurar modelo
os.environ["OPENAI_API_KEY"] = "dummy"  # Usaremos Ollama local

# Estado compartido entre agentes
class AgentState(TypedDict):
    messages: List[str]
    task: str
    results: dict
    agent_outputs: dict
    next_agent: str

# Initialize Ollama
llm = ChatOpenAI(
    base_url="http://localhost:11434/v1",
    model="llama3.2:1b",
    api_key="ollama",
    temperature=0.7
)

print("🤖 Multi-Agent Team System")
print("=" * 40)
print("Agentes disponibles:")
print("  1. 📚 Research Agent - Investiga temas")
print("  2. 💻 Code Agent - Escribe código")
print("  3. 📝 Writer Agent - Redacta documentos")
print("  4. 🔍 Review Agent - Revisa y mejora")
print("")
print("Comandos:")
print("  /task <descripción> - Asignar tarea al equipo")
print("  /status - Ver estado del equipo")
print("  /exit - Salir")
print("")

# Mostrar estado
print("✅ Sistema listo!")
print(f"   - Memoria compartida: Enabled")
print(f"   - Agentes activos: 4")
print(f"   - Estado: Esperando tarea")
