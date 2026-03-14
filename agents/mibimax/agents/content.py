"""
Content Agent - Manages content creation and transcription
"""

from .base_agent import BaseAgent, AgentContext

class ContentAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            name="Content",
            role="Gestor de Contenido",
            description="Transcribe, formatea y gestiona contenido"
        )
    
    def execute(self, context: AgentContext) -> AgentContext:
        task = context["task"]
        
        context["output_data"] = {
            "action": "content_processing",
            "status": "processed",
            "result": f"Contenido procesado: {task[:50]}..."
        }
        
        return context
