"""
API Wrapper for MiMultiMax Orchestrator
Exposes the agents via HTTP API
"""

import sys
sys.path.insert(0, '/root/.openclaw/workspace/agents/mibimax')

from orchestrator import run_task, get_session_memory, MiMultiMaxOrchestrator

def execute_task(task: str, session_id: str = None):
    """Ejecuta una tarea"""
    return run_task(task, session_id)

def get_memory(session_id: str):
    """Obtiene la memoria"""
    return get_session_memory(session_id)

def list_agents():
    """Lista agentes disponibles"""
    return {
        "researcher": "Investiga y analiza información",
        "coder": "Genera código y desarrolla",
        "finance": "Analiza finanzas y presupuestos",
        "content": "Gestiona contenido y transcripciones",
        "writer": "Escribe y resume contenido"
    }

def get_status():
    """Estado del sistema"""
    return {
        "status": "online",
        "langgraph": "available",
        "agents": list_agents(),
        "memory": "postgresql"
    }

if __name__ == "__main__":
    print(get_status())
