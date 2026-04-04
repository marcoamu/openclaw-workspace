#!/usr/bin/env python3
"""
Self-Reflection Agent - Runs nightly to analyze and improve the research process.
"""

import os
import sys
from datetime import datetime, timedelta

# Add workspace to path
sys.path.insert(0, '/root/.openclaw/workspace')

from crewai import Agent, Task, Crew, Process
from kanban_crew import get_db

# Use Ollama for self-reflection (fast, local)
MINIMAX_LLM = "ollama/llama3.2:1b"

SELF_IMPROVE_PROMPT = """You are a self-improving AI system.

Analyze today's execution of the trend research agent.

Focus on:

1. Process quality:
- What worked well?
- What failed or was inefficient?

2. Source evaluation:
- Which sources produced high-value insights?
- Which sources produced noise?

3. Decision quality:
- Were the selected top trends truly the most relevant?
- What was missed?

4. Bias detection:
- Any patterns of over/under-representation?

5. Improvement actions:
- Specific, actionable changes for tomorrow
- Changes in sources, prompts, filtering, or prioritization

Be critical, precise, and actionable.
Avoid generic statements."""

self_improve_agent = Agent(
    role="Self-Improvement Analyst",
    goal="Continuously improve the research process through critical analysis",
    backstory="""You are a meta-cognitive AI that analyzes the performance of other AI agents.
    You are critical, precise, and focus on actionable insights.""",
    verbose=True,
    llm=MINIMAX_LLM,
)

def run_self_reflection():
    """Run nightly self-reflection analysis."""
    print(f"🌙 Self-Reflection started at {datetime.now()}")
    
    conn = get_db()
    cur = conn.cursor()
    
    # Get tasks from last 24 hours
    yesterday = datetime.now() - timedelta(days=1)
    
    cur.execute("""
        SELECT id, title, result_text, agent, created_at 
        FROM kanban_tasks 
        WHERE created_at >= %s
        ORDER BY created_at DESC
    """, (yesterday,))
    
    tasks = cur.fetchall()
    
    if not tasks:
        print("No tasks found in last 24 hours. Checking recent...")
        cur.execute("""
            SELECT id, title, result_text, agent, created_at 
            FROM kanban_tasks 
            WHERE status IN ('done', 'review')
            ORDER BY created_at DESC
            LIMIT 10
        """)
        tasks = cur.fetchall()
    
    # Build context
    context = f"Tasks from last 24 hours ({len(tasks)} tasks):\n\n"
    for t in tasks:
        context += f"[{t[4].strftime('%Y-%m-%d %H:%M')}] {t[3]} - {t[1]}\n"
        if t[2]:
            context += f"  Result: {t[2][:300]}...\n"
        context += "\n"
    
    cur.close()
    conn.close()
    
    # Create analysis task
    analysis_task = Task(
        description=f"""Analyze this research execution and provide actionable improvements:

{context}

Provide a structured improvement report with:
1. What worked well
2. What failed or was inefficient  
3. Source quality evaluation
4. Decision quality assessment
5. Specific improvement actions for tomorrow

Be critical and precise. No generic statements.""",
        agent=self_improve_agent,
        expected_output="A structured improvement report with specific, actionable items"
    )
    
    crew = Crew(
        agents=[self_improve_agent],
        tasks=[analysis_task],
        process=Process.sequential,
        verbose=True
    )
    
    print("🤔 Running self-reflection analysis...")
    result = crew.kickoff()
    
    # Save result to file
    output_file = f"/root/.obsidian/Research/AutoReflexion/self_reflection_{datetime.now().strftime('%Y%m%d')}.md"
    with open(output_file, 'w') as f:
        f.write(f"# Self-Reflection Report - {datetime.now().strftime('%Y-%m-%d')}\n\n")
        f.write(f"## Analysis Result\n\n")
        f.write(str(result))
    
    print(f"✅ Reflection saved to {output_file}")
    return str(result)

if __name__ == "__main__":
    try:
        result = run_self_reflection()
        print("\n📊 RESULT:")
        print(result[:1000] if len(str(result)) > 1000 else result)
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
