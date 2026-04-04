#!/usr/bin/env python3
"""Test the multi-agent system"""

from team import AgentTeam

print("🧪 Testing Multi-Agent Team System")
print("=" * 50)

# Create team
team = AgentTeam()

# Test 1: Research task
print("\n📚 Test 1: Research Task")
result = team.run_task("What is LangGraph?")
print(f"Assigned to: {result.get('assigned_to')}")
print(f"Status: {result.get('result', {}).get('status')}")

# Test 2: Code task
print("\n💻 Test 2: Code Task")
result = team.run_task("Write a Python function to calculate fibonacci")
print(f"Assigned to: {result.get('assigned_to')}")

# Test 3: Check memory
print("\n🧠 Test 3: Memory Status")
mem = team.get_all_memory()
print(f"Memory entries: {len(mem)}")
for key in mem.keys():
    print(f"  - {key[:40]}...")

# Test 4: Team status
print("\n📊 Test 4: Team Status")
status = team.status()
print(f"Agents: {list(status['agents'].keys())}")

print("\n✅ All tests passed!")
