"""
MiMultiMax - Multi-Agent Orchestrator with LangGraph
"""

import os
import uuid
from typing import TypedDict, List
from datetime import datetime

from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver

from agents import (
    ResearcherAgent, CoderAgent, FinanceAgent, 
    ContentAgent, WriterAgent, AgentContext
)
from memory.shared_memory import memory

AGENTS = {
    "researcher": ResearcherAgent(),
    "coder": CoderAgent(),
    "finance": FinanceAgent(),
    "content": ContentAgent(),
    "writer": WriterAgent()
}

class OrchestratorState(TypedDict):
    session_id: str
    task: str
    current_agent: str
    agent_results: dict
    final_result: str
    error: str

class MiMultiMaxOrchestrator:
    def __init__(self):
        self.session_id = str(uuid.uuid4())
        self.checkpointer = MemorySaver()
        self.graph = self._build_graph()
    
    def _build_graph(self):
        g = StateGraph(OrchestratorState)
        
        g.add_node("router", self._router_node)
        g.add_node("researcher", self._researcher_node)
        g.add_node("coder", self._coder_node)
        g.add_node("finance", self._finance_node)
        g.add_node("content", self._content_node)
        g.add_node("writer", self._writer_node)
        g.add_node("finalize", self._finalize_node)
        
        g.set_entry_point("router")
        g.add_conditional_edges("router", self._route_to_agent, 
            ["researcher", "coder", "finance", "content", "writer"])
        
        g.add_edge("researcher", "writer")
        g.add_edge("coder", "writer")
        g.add_edge("finance", "writer")
        g.add_edge("content", "writer")
        g.add_edge("writer", "finalize")
        g.add_edge("finalize", END)
        
        return g.compile(checkpointer=self.checkpointer)
    
    def _route_to_agent(self, state: OrchestratorState) -> str:
        task = state["task"].lower()
        if any(w in task for w in ["busca", "investiga", "research"]): return "researcher"
        if any(w in task for w in ["codigo", "programa", "code"]): return "coder"
        if any(w in task for w in ["finanza", "dinero", "gasto"]): return "finance"
        if any(w in task for w in ["contenido", "video", "tiktok"]): return "content"
        return "researcher"
    
    def _router_node(self, state: OrchestratorState) -> OrchestratorState:
        state["current_agent"] = self._route_to_agent(state)
        return state
    
    def _run_agent(self, agent_name: str, task: str, session_id: str) -> dict:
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
        result = self._run_agent("researcher", state["task"], state["session_id"])
        state["agent_results"]["researcher"] = result
        memory.write("researcher", "last_result", result, state["session_id"])
        return state
    
    def _coder_node(self, state: OrchestratorState) -> OrchestratorState:
        result = self._run_agent("coder", state["task"], state["session_id"])
        state["agent_results"]["coder"] = result
        memory.write("coder", "last_result", result, state["session_id"])
        return state
    
    def _finance_node(self, state: OrchestratorState) -> OrchestratorState:
        result = self._run_agent("finance", state["task"], state["session_id"])
        state["agent_results"]["finance"] = result
        memory.write("finance", "last_result", result, state["session_id"])
        return state
    
    def _content_node(self, state: OrchestratorState) -> OrchestratorState:
        result = self._run_agent("content", state["task"], state["session_id"])
        state["agent_results"]["content"] = result
        memory.write("content", "last_result", result, state["session_id"])
        return state
    
    def _writer_node(self, state: OrchestratorState) -> OrchestratorState:
        all_results = memory.read_all(state["session_id"])
        results_summary = "\n\n".join([f"## {k.upper()}\n{str(v)[:300]}" for k,v in all_results.items()])
        task = f"Combina: {state['task']}\n\n{results_summary}"
        result = self._run_agent("writer", task, state["session_id"])
        state["agent_results"]["writer"] = result
        return state
    
    def _finalize_node(self, state: OrchestratorState) -> OrchestratorState:
        writer_result = state["agent_results"].get("writer", {})
        state["final_result"] = writer_result.get("content", "Sin resultado")
        return state
    
    def run(self, task: str, session_id: str = None) -> dict:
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
        
        # Add thread_id to config
        config = {"configurable": {"thread_id": session_id}}
        
        try:
            result = self.graph.invoke(initial_state, config)
            return {
                "status": "completed",
                "session_id": session_id,
                "results": result.get("agent_results", {}),
                "final": result.get("final_result", "")
            }
        except Exception as e:
            return {"status": "error", "error": str(e)}

def run_task(task: str, session_id: str = None) -> dict:
    orch = MiMultiMaxOrchestrator()
    return orch.run(task, session_id)

def get_session_memory(session_id: str) -> dict:
    return memory.read_all(session_id)

if __name__ == "__main__":
    print("🤖 LangGraph Orchestrator ready!")
