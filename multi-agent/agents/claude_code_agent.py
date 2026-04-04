"""
Claude Code Agent - Agente para tareas de código complejas
"""

import subprocess
import os
from typing import Dict, Any

class ClaudeCodeAgent:
    def __init__(self, memory):
        self.memory = memory
        self.name = "Claude Code Agent"
        
    def execute_task(self, task: str, category: str = "general") -> Dict[str, Any]:
        """Ejecuta una tarea usando Claude Code"""
        
        # Guardar la tarea en memoria
        self.memory.write("current_claude_task", task, self.name)
        
        try:
            # Determinar el tipo de tarea
            if any(w in task.lower() for w in ["vue", "react", "frontend", "css", "html", "componente", "ui"]):
                # Frontend task
                result = self._run_frontend_task(task)
            elif any(w in task.lower() for w in ["api", "backend", "python", "database", "docker"]):
                # Backend task
                result = self._run_backend_task(task)
            else:
                # General task
                result = self._run_general_task(task)
            
            # Guardar resultado
            self.memory.write(f"claude_result_{task[:30]}", str(result)[:500], self.name)
            
            return {
                "status": "success",
                "result": result,
                "category": category
            }
            
        except Exception as e:
            return {
                "status": "error",
                "error": str(e),
                "category": category
            }
    
    def _run_frontend_task(self, task: str) -> str:
        """Ejecuta tarea de frontend"""
        cmd = [
            "claude", "-p", 
            f"Eres experto en frontend Vue.js y React. {task}",
            "--allowed-tools", "Bash,Read,Edit,Write,Glob,Grep",
            "--effort", "high"
        ]
        
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=120,
            cwd="/root/.openclaw/workspace/mibimax-app/frontend"
        )
        
        return f"[Frontend] {result.stdout[:500]}" if result.returncode == 0 else f"[Frontend Error] {result.stderr[:200]}"
    
    def _run_backend_task(self, task: str) -> str:
        """Ejecuta tarea de backend"""
        cmd = [
            "claude", "-p",
            f"Eres experto en backend Python, FastAPI y PostgreSQL. {task}",
            "--allowed-tools", "Bash,Read,Edit,Write,Glob,Grep",
            "--effort", "high"
        ]
        
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=120,
            cwd="/root/.openclaw/workspace/mibimax-app/backend"
        )
        
        return f"[Backend] {result.stdout[:500]}" if result.returncode == 0 else f"[Backend Error] {result.stderr[:200]}"
    
    def _run_general_task(self, task: str) -> str:
        """Ejecuta tarea general"""
        cmd = [
            "claude", "-p",
            f"Eres un asistente útil. {task}",
            "--allowed-tools", "Bash,Read,Write",
            "--effort", "medium"
        ]
        
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=60
        )
        
        return result.stdout[:500] if result.returncode == 0 else f"Error: {result.stderr[:200]}"
    
    def get_summary(self) -> str:
        return "Claude Code Agent - Código complejo, frontend, backend"
