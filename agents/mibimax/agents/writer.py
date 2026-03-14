"""
Writer Agent - Creates written content
"""

from .base_agent import BaseAgent, AgentContext
import subprocess
import os

class WriterAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            name="Writer",
            role="Redactor",
            description="Escribe resúmenes, posts y documentos"
        )
    
    def execute(self, context: AgentContext) -> AgentContext:
        # Get context from memory
        from ..memory.shared_memory import memory
        context_data = memory.read_all(context["session_id"])
        
        task = context["task"]
        
        # Build context prompt
        context_str = ""
        if context_data:
            context_str = f"\n\nContexto de otros agentes:\n{str(context_data)[:500]}"
        
        prompt = f"""Eres un redactor profesional. Escribe contenido de alta calidad.

 TAREA: {task}
{context_str}

Escribe de forma clara, profesional y concisa."""
        
        result = self._call_claude(prompt)
        
        context["output_data"] = {
            "content": result,
            "word_count": len(result.split()),
            "style": "professional"
        }
        
        return context
    
    def _call_claude(self, prompt: str) -> str:
        env = {
            'ANTHROPIC_BASE_URL': 'https://api.minimax.io/anthropic',
            'ANTHROPIC_AUTH_TOKEN': 'sk-cp-GqHpEplSm4tcY6gLqJvCVyLQgu-Sv7BRQyIs3gD1wHlJm8gFQACI1Pl-XLM8jVb2PeyKe6vIY40RWrRdo1dVA5W1t0B6P8mOfsFdXhalkhFXoinBmZLGYtU',
            'ANTHROPIC_MODEL': 'MiniMax-M2.5'
        }
        
        try:
            result = subprocess.run(
                ['/usr/local/bin/claude', '--print', prompt],
                capture_output=True,
                text=True,
                env={**os.environ, **env},
                timeout=60
            )
            return result.stdout if result.returncode == 0 else "Error escribiendo"
        except:
            return "Writer no disponible"
