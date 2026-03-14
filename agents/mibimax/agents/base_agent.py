"""
Base Agent Class - All agents inherit from this
"""

from typing import TypedDict, List, Any
from abc import ABC, abstractmethod

class AgentContext(TypedDict):
    """Contexto del agente"""
    name: str
    role: str
    task: str
    input_data: Any
    output_data: Any
    memory: dict
    session_id: str

class BaseAgent(ABC):
    """Clase base para todos los agentes"""
    
    def __init__(self, name: str, role: str, description: str):
        self.name = name
        self.role = role
        self.description = description
    
    @abstractmethod
    def execute(self, context: AgentContext) -> AgentContext:
        """Ejecuta la tarea del agente"""
        pass
    
    def get_info(self) -> dict:
        """Retorna información del agente"""
        return {
            "name": self.name,
            "role": self.role,
            "description": self.description
        }
