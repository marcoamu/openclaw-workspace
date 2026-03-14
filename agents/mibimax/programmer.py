"""
Programmer Agent - Claude Code + LangGraph Orchestration
Me (OpenClaw) orquestro -> LangGraph coordina -> Claude Code ejecuta
"""

import subprocess
import json
from typing import TypedDict, List
from langgraph.graph import StateGraph, END

# Claude Code wrapper
CLAUDE_CMD = "/usr/local/bin/claude --print"

class ProgrammerState(TypedDict):
    """Estado del agente programador"""
    task: str
    result: str
    code: str
    errors: List[str]

def call_claude(prompt: str) -> str:
    """Ejecuta Claude Code con MiniMax"""
    env = {
        'ANTHROPIC_BASE_URL': 'https://api.minimax.io/anthropic',
        'ANTHROPIC_AUTH_TOKEN': 'sk-cp-GqHpEplSm4tcY6gLqJvCVyLQgu-Sv7BRQyIs3gD1wHlJm8gFQACI1Pl-XLM8jVb2PeyKe6vIY40RWrRdo1dVA5W1t0B6P8mOfsFdXhalkhFXoinBmZLGYtU',
        'ANTHROPIC_MODEL': 'MiniMax-M2.5'
    }
    
    result = subprocess.run(
        CLAUDE_CMD.split() + [prompt],
        capture_output=True,
        text=True,
        env={**subprocess.os.environ, **env},
        timeout=60
    )
    return result.stdout if result.returncode == 0 else result.stderr

def code_task_node(state: ProgrammerState) -> ProgrammerState:
    """Nodo que ejecuta la tarea de código"""
    prompt = f"""Eres un programador Full Stack experto.
Proyecto: AI Media App en /root/.openclaw/workspace/ai-media-app/
API: puerto 3001, Static: puerto 4000
Base de datos: PostgreSQL knowledge_base

TAREA: {state['task']}

Genera solo código funcional. Si es frontend, genera HTML/JS. Si es backend, genera Node.js."""
    
    result = call_claude(prompt)
    return {**state, "result": result}

def review_node(state: ProgrammerState) -> ProgrammerState:
    """Nodo que revisa el código generado"""
    if "error" in state["result"].lower() or "Error" in state["result"]:
        errors = ["Código con errores - revisar"]
    else:
        errors = []
    
    return {**state, "errors": errors}

# Build graph
graph = StateGraph(ProgrammerState)
graph.add_node("code", code_task_node)
graph.add_node("review", review_node)
graph.set_entry_point("code")
graph.add_edge("code", "review")
graph.add_edge("review", END)

programmer_agent = graph.compile()

def run_programmer_task(task: str) -> str:
    """Ejecuta una tarea de programación"""
    result = programmer_agent.invoke({"task": task, "result": "", "code": "", "errors": []})
    return result["result"]

if __name__ == "__main__":
    print("🤖 Programmer Agent (Claude Code + LangGraph) listo!")
    print("Uso: run_programmer_task('tu tarea de código')")
