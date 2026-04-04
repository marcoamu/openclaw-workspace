"""
OpenClaw Agent - Agente basado en OpenClaw con MiniMax
"""

import subprocess
import json
from typing import Dict, Any

class OpenClawAgent:
    def __init__(self, memory):
        self.memory = memory
        self.name = "OpenClaw (MiniMax)"
        
    def research(self, query: str) -> Dict[str, Any]:
        """Investiga usando OpenClaw"""
        self.memory.write("openclaw_task", query, self.name)
        
        try:
            # Use openclawn CLI for research
            result = subprocess.run(
                ["openclawn", "--model", "MiniMax-M2.5", 
                 f"Research and provide detailed information about: {query}"],
                capture_output=True,
                text=True,
                timeout=60
            )
            
            output = result.stdout if result.returncode == 0 else result.stderr
            
            # Guardar en memoria
            self.memory.write(f"research_{query[:30]}", output[:1000], self.name)
            
            return {
                "status": "success",
                "result": output[:500],
                "query": query
            }
        except Exception as e:
            return {
                "status": "error", 
                "error": str(e),
                "query": query
            }
    
    def review_code(self, code: str) -> Dict[str, Any]:
        """Revisa código usando OpenClaw"""
        try:
            prompt = f"""Review this code and provide detailed feedback:
- What is good
- Areas to improve
- Specific suggestions

Code:
{code[:2000]}
"""
            result = subprocess.run(
                ["openclawn", "--model", "MiniMax-M2.5", prompt],
                capture_output=True,
                text=True,
                timeout=60
            )
            
            output = result.stdout if result.returncode == 0 else result.stderr
            self.memory.write("last_review", output[:500], self.name)
            
            return {"status": "success", "review": output[:500]}
        except Exception as e:
            return {"status": "error", "error": str(e)}
    
    def analyze(self, topic: str, analysis_type: str = "general") -> Dict[str, Any]:
        """Análisis de cualquier tema"""
        try:
            prompt = f"Analyze: {topic}. Type: {analysis_type}"
            result = subprocess.run(
                ["openclawn", "--model", "MiniMax-M2.5", prompt],
                capture_output=True,
                text=True,
                timeout=60
            )
            
            return {
                "status": "success",
                "analysis": result.stdout[:500] if result.returncode == 0 else result.stderr[:200],
                "topic": topic
            }
        except Exception as e:
            return {"status": "error", "error": str(e)}
    
    def get_summary(self) -> str:
        return "OpenClaw Agent - MiniMax-M2.5 para investigación y análisis"
