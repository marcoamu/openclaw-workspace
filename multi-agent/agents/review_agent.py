"""
Review Agent - Revisa y mejora trabajo de otros agentes
"""

from typing import Dict, Any

class ReviewAgent:
    def __init__(self, llm, memory):
        self.llm = llm
        self.memory = memory
        self.name = "Review Agent"
        
    def review(self, item_type: str, item_id: str) -> Dict[str, Any]:
        """Revisa un item"""
        # Leer el item de memoria
        item = self.memory.read(f"{item_type}_{item_id}")
        
        if not item:
            return {"error": "Item not found in memory"}
        
        response = self.llm.invoke(f"""
You are a review agent. Review this {item_type}:

{item[:1000]}

Provide:
1. What's good
2. Areas to improve
3. Specific suggestions
4. Rating (1-10)

Be constructive and detailed.
""")
        
        review = response.content
        
        # Guardar revisión
        self.memory.write(f"review_{item_type}_{item_id}", review, self.name)
        
        return {
            "item_type": item_type,
            "item_id": item_id,
            "review": review
        }
    
    def get_summary(self) -> str:
        return f"Review Agent - Reviews work from other agents"
