"""
Writer Agent - Escribe documentos y contenido
"""

from typing import Dict, Any

class WriterAgent:
    def __init__(self, llm, memory):
        self.llm = llm
        self.memory = memory
        self.name = "Writer Agent"
        
    def write(self, topic: str, format: str = "document") -> Dict[str, Any]:
        """Escribe contenido sobre un tema"""
        # Obtener contexto
        research = self.memory.read(f"research_{topic[:30]}")
        code = self.memory.read(f"code_{topic[:20]}")
        
        prompt = f"""
You are a writer agent. Write content about: {topic}

Format: {format}

"""
        
        if research:
            prompt += f"Research findings: {research[:500]}\n"
        if code:
            prompt += f"Code reference: {code[:300]}\n"
        
        prompt += "\nWrite engaging, clear content."
        
        response = self.llm.invoke(prompt)
        content = response.content
        
        # Guardar
        self.memory.write(f"content_{topic[:20]}", content, self.name)
        
        return {
            "topic": topic,
            "format": format,
            "content": content
        }
    
    def get_summary(self) -> str:
        return f"Writer Agent - Has created content"
