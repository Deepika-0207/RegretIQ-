"""Manual check of the REAL services (needs backend/.env with your keys).

Run from the project root:   python -m scripts.live_check
"""
from backend.ai_analysis import analyze_decision
from backend.hindsight_memory import retrieve_memories, store_experience

print("1) Storing a test experience in Hindsight...")
store_experience(
    "A business reduced customer support staffing by 15%. "
    "As a result, customer resolution time increased."
)
print("   OK")

print("2) Recalling memories...")
memories = retrieve_memories("Previous customer support staffing reductions and outcomes")
for memory in memories:
    print("   -", memory)
if not memories:
    print("   (none yet - Hindsight may still be processing; try again in a minute)")

print("3) Asking Groq for an analysis...")
result = analyze_decision(
    {
        "decision": "Reduce customer support budget",
        "context": "Objective: reduce operating expenses. Support costs are rising.",
    },
    memories,
)
print("   Recommendation:", result["recommendation"])
print("   Confidence:", result["confidence_level"])
print("\nAll three services work.")
