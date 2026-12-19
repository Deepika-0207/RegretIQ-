
from backend.hindsight_memory import retrieve_memories
from backend.ai_analysis import analyze_decision

decision = {
    "decision": "Reduce customer support budget by 25%",
    "objective": "Reduce operating expenses",
    "time_horizon": "6 months",
    "current_situation": "Customer support costs are increasing",
    "expected_benefit": "Lower operating costs"
}

query = """
Previous customer support budget reductions,
staffing decisions and their actual business outcomes.
What lessons were learned from these decisions?
"""

print("Retrieving memories from Hindsight...")

historical_memories = retrieve_memories(query)

print("\nRetrieved memories:")

if historical_memories:
    for memory in historical_memories:
        print("-", memory)
else:
    print("No relevant memories found.")

print("\nGenerating AI analysis...")

result = analyze_decision(decision, historical_memories)

print("\n========== REGRETLAB ANALYSIS ==========")

for key, value in result.items():
    print(f"\n{key.upper()}:\n{value}")
