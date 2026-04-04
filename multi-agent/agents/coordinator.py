"""
Coordinator Agent - Coordina el trabajo entre todos los agentes
"""

from typing import Dict, Any

class CoordinatorAgent:
    def __init__(self, agents: Dict, memory):
        self.agents = agents
        self.memory = memory
        self.name = "Coordinator"
        
    def assign_task(self, task: str) -> Dict[str, Any]:
        """Asigna una tarea al agente apropiado"""
        task_lower = task.lower()
        
        # Determinar qué agente según complejidad y tipo
        # PRIORIDAD 1: Claude Code para tareas de código complejo
        if any(w in task_lower for w in ["complex", "complejo", "refactor", "migrate", "build", "create component", "create api", "create endpoint"]):
            agent_name = "claude_code"
            action = "execute_task"
            
        # PRIORIDAD 2: OpenClaw para investigación y análisis profundo
        elif any(w in task_lower for w in ["research", "investiga", "buscar", "analiza", "investigar", "review code", "revisar código", "audit"]):
            if "review" in task_lower or "audit" in task_lower or "revisar" in task_lower:
                agent_name = "openclaw"
                action = "review_code"
            else:
                agent_name = "openclaw"
                action = "research"
                
        # PRIORIDAD 3: Ollama agents para tareas simples
        elif any(w in task_lower for w in ["research", "investiga", "busca"]):
            agent_name = "research"
            action = "research"
        elif any(w in task_lower for w in ["code", "program", "script", "python", "función"]):
            agent_name = "code"
            action = "write_code"
        elif any(w in task_lower for w in ["write", "escribe", "document", "articulo"]):
            agent_name = "writer"
            action = "write"
        else:
            # Default
            agent_name = "research"
            action = "research"
        
        # Ejecutar
        agent = self.agents.get(agent_name)
        if not agent:
            return {"error": f"Agent {agent_name} not found"}
        
        # Ejecutar según acción
        if action == "execute_task":
            result = agent.execute_task(task, "complex")
        elif action == "research":
            result = agent.research(task)
        elif action == "review_code":
            result = agent.review_code(task)
        elif action == "write_code":
            result = agent.write_code(task)
        elif action == "write":
            result = agent.write(task)
        else:
            result = agent.review("task", task[:20])
        
        # Registrar
        self.memory.write("last_task", task, self.name)
        self.memory.write("last_result", str(result)[:500], self.name)
        
        return {
            "task": task,
            "assigned_to": agent_name,
            "action": action,
            "result": result
        }
    
    def get_team_status(self) -> Dict[str, Any]:
        """Estado del equipo"""
        return {
            "agents": {name: agent.get_summary() for name, agent in self.agents.items()},
            "memory_size": len(self.memory.read_all()),
            "recent_tasks": [h["key"] for h in self.memory.get_history(5)]
        }
