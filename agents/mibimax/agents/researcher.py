"""
Researcher Agent - Searches and analyzes information
"""

from .base_agent import BaseAgent, AgentContext
import subprocess
import os

class ResearcherAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            name="Researcher",
            role="Investigador",
            description="Busca y analiza información de fuentes diversas"
        )
    
    def execute(self, context: AgentContext) -> AgentContext:
        task = context["task"]
        
        # Use Claude Code for research
        prompt = f"""Eres un investigador experto. Investiga sobre: {task}

Proporciona:
1. Resumen de la información más relevante
2. Fuentes principales
3. Puntos clave
4. Análisis crítico

Sé conciso y profesional."""
        
        result = self._call_claude(prompt)
        
        context["output_data"] = {
            "summary": result,
            "sources": [],
            "key_points": [],
            "analysis": "Completado por Researcher Agent"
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
            return result.stdout if result.returncode == 0 else "Error en investigación"
        except:
            return "Investigación no disponible"
