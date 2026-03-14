"""
MiMultiMax - Multi-Agent Orchestrator with LangGraph
Coordina múltiples agentes especializados con memoria compartida
"""

import os
import uuid
from typing import TypedDict, List
from datetime import datetime

# Try to import LangGraph, fallback to simple orchestration
try:
    from langgraph.graph import StateGraph, END
    from langgraph.checkpoint.memory import MemorySaver
    LANGGRAPH_AVAILABLE = True
except:
    LANGGRAPH_AVAILABLE = False
    print("⚠️ LangGraph not available - using simple orchestration")

from agents import (
    ResearcherAgent, CoderAgent, FinanceAgent, 
    ContentAgent, WriterAgent, AgentContext
)
from memory.shared_memory import memory

# Agent instances
AGENTS = {
    "researcher": ResearcherAgent(),
    "coder": CoderAgent(),
    "finance": FinanceAgent(),
    "content": ContentAgent(),
    "writer": WriterAgent()
}

class OrchestratorState(TypedDict):
    """Estado del orquestador"""
    session_id: str
    task: str
    current_agent: str
    agent_results: dict
    final_result: str
    error: str

class MiMultiMaxOrchestrator:
    """Orquestador principal de agentes"""
    
    def __init__(self):
        self.session_id = str(uuid.uuid4())
        if LANGGRAPH_AVAILABLE:
            self.graph = self._build_graph()
    
    def _build_graph(self):
        """Construye el grafo de LangGraph"""
        from langgraph.graph import StateGraph, END
        
        g = StateGraph(OrchestratorState)
        
        # Nodos
        g.add_node("router", self._router_node)
        g.add_node("researcher", self._researcher_node)
        g.add_node("coder", self._coder_node)
        g.add_node("finance", self._finance_node)
        g.add_node("content", self._content_node)
        g.add_node("writer", self._writer_node)
        g.add_node("finalize", self._finalize_node)
        
        # Flujo
        g.set_entry_point("router")
        g.add_edge("researcher", "writer")
        g.add_edge("coder", "writer")
        g.add_edge("finance", "writer")
        g.add_edge("content", "writer")
        g.add_edge("writer", "finalize")
        g.add_edge("finalize", END)
        
        return g.compile(checkpointer=MemorySaver())
    
    def _router_node(self, state: OrchestratorState) -> OrchestratorState:
        """Determina qué agente(s) usar"""
        task = state["task"].lower()
        
        agents_to_run = []
        
        if any(w in task for w in ["busca", "investiga", "research", "analiza", "buscar"]):
            agents_to_run.append("researcher")
        if any(w in task for w in ["codigo", "programa", "code", "desarrolla", "crea", "frontend", "backend"]):
            agents_to_run.append("coder")
        if any(w in task for w in ["finanza", "dinero", "gasto", "ingreso", "presupuesto"]):
            agents_to_run.append("finance")
        if any(w in task for w in ["contenido", "video", "transcribe", "tiktok", "youtube"]):
            agents_to_run.append("content")
        if not agents_to_run:
            agents_to_run = ["researcher"]  # Default
        
        state["current_agent"] = agents_to_run[0]
        
        # Guardar en memoria
        memory.write("system", "agents_to_run", agents_to_run, state["session_id"])
        
        return state
    
    def _run_agent(self, agent_name: str, task: str, session_id: str) -> dict:
        """Ejecuta un agente específico"""
        agent = AGENTS.get(agent_name)
        if not agent:
            return {"error": f"Agent {agent_name} not found"}
        
        context: AgentContext = {
            "name": agent_name,
            "role": agent.role,
            "task": task,
            "input_data": {},
            "output_data": {},
            "memory": {},
            "session_id": session_id
        }
        
        try:
            result = agent.execute(context)
            return result.get("output_data", {})
        except Exception as e:
            return {"error": str(e)}
    
    def _researcher_node(self, state: OrchestratorState) -> OrchestratorState:
        """Nodo investigador"""
        result = self._run_agent("researcher", state["task"], state["session_id"])
        state["agent_results"]["researcher"] = result
        
        # Guardar en memoria compartida
        memory.write("researcher", "last_result", result, state["session_id"])
        
        return state
    
    def _coder_node(self, state: OrchestratorState) -> OrchestratorState:
        """Nodo programador"""
        result = self._run_agent("coder", state["task"], state["session_id"])
        state["agent_results"]["coder"] = result
        
        memory.write("coder", "last_result", result, state["session_id"])
        
        return state
    
    def _finance_node(self, state: OrchestratorState) -> OrchestratorState:
        """Nodo finanzas"""
        result = self._run_agent("finance", state["task"], state["session_id"])
        state["agent_results"]["finance"] = result
        
        memory.write("finance", "last_result", result, state["session_id"])
        
        return state
    
    def _content_node(self, state: OrchestratorState) -> OrchestratorState:
        """Nodo contenido"""
        result = self._run_agent("content", state["task"], state["session_id"])
        state["agent_results"]["content"] = result
        
        memory.write("content", "last_result", result, state["session_id"])
        
        return state
    
    def _writer_node(self, state: OrchestratorState) -> OrchestratorState:
        """Nodo redactor - combina resultados"""
        # Read from shared memory
        all_results = memory.read_all(state["session_id"])
        
        # Create combined prompt
        results_summary = "\n\n".join([
            f"## {k.upper()}\n{str(v)[:300]}"
            for k, v in all_results.items()
        ])
        
        task = f"""Combina y redige el siguiente resultado de manera profesional:

TAREA ORIGINAL: {state['task']}

RESULTADOS DE AGENTES:
{results_summary}

Escribe una respuesta clara y profesional."""
        
        result = self._run_agent("writer", task, state["session_id"])
        state["agent_results"]["writer"] = result
        
        return state
    
    def _finalize_node(self, state: OrchestratorState) -> OrchestratorState:
        """Nodo final"""
        writer_result = state["agent_results"].get("writer", {})
        state["final_result"] = writer_result.get("content", "Sin resultado")
        
        return state
    
    def run(self, task: str, session_id: str = None) -> dict:
        """Ejecuta el workflow"""
        if not session_id:
            session_id = self.session_id
        
        initial_state: OrchestratorState = {
            "session_id": session_id,
            "task": task,
            "current_agent": "router",
            "agent_results": {},
            "final_result": "",
            "error": ""
        }
        
        if LANGGRAPH_AVAILABLE:
            try:
                result = self.graph.invoke(initial_state)
                return {
                    "status": "completed",
                    "session_id": session_id,
                    "results": result.get("agent_results", {}),
                    "final": result.get("final_result", "")
                }
            except Exception as e:
                return {"status": "error", "error": str(e)}
        else:
            # Fallback: simple sequential execution
            return self._run_simple(task, session_id)
    
    def _run_simple(self, task: str, session_id: str) -> dict:
        """Ejecución simple sin LangGraph"""
        # Route
        task_lower = task.lower()
        agents = []
        if any(w in task_lower for w in ["busca", "investiga"]): agents.append("researcher")
        if any(w in task_lower for w in ["codigo", "programa", "crea"]): agents.append("coder")
        if any(w in task_lower for w in ["finanza", "dinero"]): agents.append("finance")
        
        results = {}
        for agent_name in agents:
            results[agent_name] = self._run_agent(agent_name, task, session_id)
        
        return {
            "status": "completed",
            "session_id": session_id,
            "results": results,
            "final": "Ejecución completada"
        }
    
    def get_memory(self, session_id: str = None) -> dict:
        """Obtiene la memoria compartida"""
        return memory.read_all(session_id or self.session_id)
    
    def clear_memory(self, session_id: str = None):
        """Limpia la memoria"""
        memory.clear(session_id or self.session_id)

# API Functions
def run_task(task: str, session_id: str = None) -> dict:
    """Función para ejecutar tareas"""
    orch = MiMultiMaxOrchestrator()
    return orch.run(task, session_id)

def get_session_memory(session_id: str) -> dict:
    """Obtiene memoria de una sesión"""
    return memory.read_all(session_id)

# Test
if __name__ == "__main__":
    print("🤖 MiMultiMax Orchestrator initialized!")
    print(f"   LangGraph: {'✅ Available' if LANGGRAPH_AVAILABLE else '❌ Not available'}")
    print(f"   Agents: {list(AGENTS.keys())}")
