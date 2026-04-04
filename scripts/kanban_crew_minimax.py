#!/usr/bin/env python3
"""
Kanban Crew Orchestrator - Uses MiniMax via backend API for intelligent reasoning
"""

import os
import sys
import time
import requests
from datetime import datetime

import psycopg2

# Database
DB_URL = "postgresql://postgres:postgres@localhost:5432/knowledge_base"
BACKEND_URL = "http://localhost:8000"

def get_db():
    return psycopg2.connect(DB_URL)

def llm_inference(prompt: str) -> str:
    """Use MiniMax through backend API."""
    try:
        response = requests.post(
            f"{BACKEND_URL}/api/llm",
            json={"prompt": prompt},
            timeout=120
        )
        if response.status_code == 200:
            return response.json().get("response", "")
        else:
            return f"Error: {response.json().get('error', 'Unknown')}"
    except Exception as e:
        return f"Error: {str(e)}"

def analyze_and_delegate(task_id: int, title: str, description: str) -> dict:
    """Use MiniMax to analyze task and decide which agent should handle it."""
    
    prompt = f"""Analyze this task and determine the best agent category:

Task: {title}
Description: {description}

Available agents:
- research: For information gathering, investigations, learning
- finance: For financial analysis, market data, investments
- frontend: For Vue.js, React, UI/UX, CSS, web interfaces
- backend: For Python, APIs, databases, server logic
- coding: For general coding tasks, debugging, scripts

Respond with ONLY ONE word: the agent category (research/finance/frontend/backend/coding) that should handle this task. If unsure, say "coding"."""

    result = llm_inference(prompt)
    category = result.strip().lower()
    
    if category not in ['research', 'finance', 'frontend', 'backend', 'coding']:
        category = 'coding'
    
    return {"category": category}

def execute_task(task_id: int, title: str, description: str, category: str) -> str:
    """Execute task using MiniMax based on category."""
    
    prompts = {
        'research': f"""Research the following topic thoroughly. Provide:
1. Executive summary
2. Key findings (at least 5)
3. Sources consulted
4. Actionable insights

Topic: {title}
Description: {description}

Be comprehensive and detailed.""",

        'finance': f"""Analyze the following financial topic. Provide:
1. Analysis
2. Key metrics
3. Market context
4. Recommendations

Topic: {title}
Description: {description}

Be data-driven and specific.""",

        'frontend': f"""Help with the following frontend task. Provide:
1. Solution approach
2. Component code (Vue.js/React)
3. Styling approach
4. Implementation notes

Topic: {title}
Description: {description}

Provide clean, modern code.""",

        'backend': f"""Help with the following backend task. Provide:
1. API design approach
2. Python/FastAPI code
3. Database queries if needed
4. Security considerations

Topic: {title}
Description: {description}

Respond in Spanish with clean code.""",

        'coding': f"""Help with the following coding task. Provide:
1. Solution approach
2. Clean, well-commented code
3. Usage examples
4. Potential issues and how to avoid them

Topic: {title}
Description: {description}

Provide the best possible solution."""
    }
    
    prompt = prompts.get(category, prompts['coding'])
    return llm_inference(prompt)

def process_one_task():
    """Process ONE task from the Kanban board"""
    
    conn = get_db()
    cur = conn.cursor()
    
    # Get oldest 'todo' task
    cur.execute("""
        SELECT id, title, description, priority, agent 
        FROM kanban_tasks 
        WHERE status = 'todo' 
        ORDER BY created_at ASC 
        LIMIT 1
    """)
    
    task = cur.fetchone()
    if not task:
        print("No tasks to process")
        cur.close()
        conn.close()
        return None
    
    task_id, title, description, priority, current_agent = task
    title = title or ""
    description = description or ""
    
    print(f"📋 Processing Task #{task_id}: {title[:50]}")
    
    # Move to in_progress
    cur.execute("""
        UPDATE kanban_tasks 
        SET status = 'inprogress', agent = %s, updated_at = NOW() 
        WHERE id = %s
    """, (current_agent or 'chief', task_id))
    conn.commit()
    
    try:
        # Step 1: Analyze and delegate
        print("  🤔 Analyzing task with MiniMax...")
        decision = analyze_and_delegate(task_id, title, description)
        category = decision["category"]
        print(f"  → Delegating to: {category}")
        
        # Step 2: Execute with MiniMax
        print(f"  ⚡ Executing with MiniMax M2.7...")
        result = execute_task(task_id, title, description, category)
        
        # Step 3: Move to REVIEW with result
        cur.execute("""
            UPDATE kanban_tasks 
            SET status = 'review', agent = %s, result_text = %s, updated_at = NOW() 
            WHERE id = %s
        """, (category, result[:5000] if result else '', task_id))
        conn.commit()
        
        print(f"  ✅ Task #{task_id} completed, moved to REVIEW")
        
    except Exception as e:
        error_msg = f"Error: {str(e)}"
        print(f"  ❌ {error_msg}")
        
        cur.execute("""
            UPDATE kanban_tasks 
            SET status = 'review', agent = 'chief', result_text = %s, updated_at = NOW() 
            WHERE id = %s
        """, (error_msg[:5000], task_id))
        conn.commit()
    
    cur.close()
    conn.close()
    
    return task_id

def run_orchestrator():
    """Main orchestrator loop"""
    print("🚀 Kanban Crew Orchestrator started...")
    print("   Using MiniMax M2.7 for intelligent reasoning")
    
    while True:
        try:
            result = process_one_task()
            if result is None:
                time.sleep(10)
            else:
                time.sleep(2)
        except Exception as e:
            print(f"❌ Orchestrator error: {e}")
            time.sleep(10)

if __name__ == "__main__":
    run_orchestrator()
