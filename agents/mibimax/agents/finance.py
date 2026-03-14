"""
Finance Agent - Analyzes financial data
"""

from .base_agent import BaseAgent, AgentContext

class FinanceAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            name="Finance",
            role="Analista Financiero",
            description="Analiza finanzas, presupuestos y gastos"
        )
    
    def execute(self, context: AgentContext) -> AgentContext:
        task = context["task"]
        
        # Get data from memory
        from ..memory.shared_memory import memory
        transacciones = memory.read("transacciones", context["session_id"]) or []
        
        # Analyze
        income = sum(t.get("importe", 0) for t in transacciones if t.get("importe", 0) > 0)
        expense = sum(t.get("importe", 0) for t in transacciones if t.get("importe", 0) < 0)
        
        context["output_data"] = {
            "total_income": income,
            "total_expense": abs(expense),
            "balance": income + expense,
            "transaction_count": len(transacciones),
            "analysis": f"Análisis de {len(transacciones)} transacciones"
        }
        
        return context
