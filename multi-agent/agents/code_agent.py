"""
Code Agent - Escribe y genera código
"""

from typing import Dict, Any

class CodeAgent:
    def __init__(self, llm, memory):
        self.llm = llm
        self.memory = memory
        self.name = "Code Agent"
        
    def write_code(self, requirement: str, language: str = "python") -> Dict[str, Any]:
        """Escribe código según requerimiento"""
        # Obtener contexto de memoria
        context = self.memory.read("last_topic") or ""
        
        response = self.llm.invoke(f"""
You are a code agent. Write {language} code for this requirement:

{requirement}

Context from research: {context}

Provide:
1. The complete code
2. Explanation of how it works
3. Any dependencies needed

Make the code clean, well-documented, and production-ready.
""")
        
        code = response.content
        
        # Guardar en memoria
        self.memory.write(f"code_{requirement[:20]}", code, self.name)
        
        return {
            "language": language,
            "code": code,
            "requirement": requirement
        }
    
    def get_summary(self) -> str:
        return f"Code Agent - Has generated code"
