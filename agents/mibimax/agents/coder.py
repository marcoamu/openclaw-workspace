"""
Coder Agent - Generates and reviews code
"""

from .base_agent import BaseAgent, AgentContext
import subprocess
import os

class CoderAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            name="Coder",
            role="Programador",
            description="Genera código, debug y refactoriza"
        )
    
    def execute(self, context: AgentContext) -> AgentContext:
        task = context["task"]
        
        prompt = f"""Eres un programador Full Stack experto.

Proyecto: AI Media App
- API: /root/.openclaw/workspace/ai-media-app/api/server.js
- Frontend: /root/.openclaw/workspace/ai-media-app/public/
- Puerto API: 3001
- Puerto Static: 4000
- DB: PostgreSQL knowledge_base

TAREA: {task}

Genera código funcional y limpio. Si es frontend: HTML/JS. Si es backend: Node.js/Express."""
        
        result = self._call_claude(prompt)
        
        context["output_data"] = {
            "code": result,
            "language": "javascript",
            "reviewed": False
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
                timeout=90
            )
            return result.stdout if result.returncode == 0 else "Error generando código"
        except:
            return "Coder no disponible"
