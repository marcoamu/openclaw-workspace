"""AgentTeam - Sistema de equipo de agentes"""

from langchain_openai import ChatOpenAI
import sys
sys.path.insert(0, '/root/.openclaw/workspace/multi-agent')

from shared_memory import SharedMemory
from agents.research_agent import ResearchAgent
from agents.code_agent import CodeAgent
from agents.writer_agent import WriterAgent
from agents.review_agent import ReviewAgent
from agents.claude_code_agent import ClaudeCodeAgent
from agents.openclaw_agent import OpenClawAgent
from agents.coordinator import CoordinatorAgent

class AgentTeam:
    """Equipo de agentes con memoria compartida"""
    
    def __init__(self):
        self.llm = ChatOpenAI(
            base_url="http://localhost:11434/v1",
            model="llama3.2:1b",
            api_key="ollama",
            temperature=0.7
        )
        
        self.memory = SharedMemory()
        
        # 6 agentes especializados
        self.agents = {
            "research": ResearchAgent(self.llm, self.memory),
            "code": CodeAgent(self.llm, self.memory),
            "writer": WriterAgent(self.llm, self.memory),
            "review": ReviewAgent(self.llm, self.memory),
            "claude_code": ClaudeCodeAgent(self.memory),
            "openclaw": OpenClawAgent(self.memory),  # Nuevo
        }
        
        self.coordinator = CoordinatorAgent(self.agents, self.memory)
        
    def run_task(self, task: str) -> dict:
        return self.coordinator.assign_task(task)
    
    def status(self) -> dict:
        return self.coordinator.get_team_status()
    
    def search_memory(self, query: str) -> list:
        return self.memory.search(query)
    
    def get_all_memory(self) -> dict:
        return self.memory.read_all()
    
    def get_agents(self) -> list:
        return list(self.agents.keys())
