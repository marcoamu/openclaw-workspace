"""
Research Agent - Investiga y busca información
"""

from typing import Dict, Any
from langchain_openai import ChatOpenAI

class ResearchAgent:
    def __init__(self, llm, memory):
        self.llm = llm
        self.memory = memory
        self.name = "Research Agent"
        
    def research(self, query: str) -> Dict[str, Any]:
        """Investiga sobre un tema"""
        # Buscar en memoria primero
        existing = self.memory.search(query)
        
        if existing:
            self.memory.write("last_research", f"Found {len(existing)} existing results for: {query}", self.name)
            return {"status": "found", "results": existing, "source": "memory"}
        
        # Realizar investigación
        response = self.llm.invoke(f"""
You are a research agent. Research thoroughly about: {query}

Provide:
1. Key findings (bullet points)
2. Important sources to check
3. Related topics
4. A brief summary

Be detailed and factual.
""")
        
        result = response.content
        
        # Guardar en memoria
        self.memory.write(f"research_{query[:30]}", result, self.name)
        self.memory.write("last_topic", query, self.name)
        
        return {
            "status": "new",
            "result": result,
            "query": query
        }
    
    def get_summary(self) -> str:
        """Obtiene resumen de investigaciones recientes"""
        history = self.memory.get_history(5)
        return f"Research Agent - {len(history)} actions performed"
