
from backend.hindsight_memory import retrieve_memories

memories = retrieve_memories(
    "Why did ABC Grocery Store experience rice shortages?"
)

print("\nMemories retrieved from Hindsight:")

if memories:
    for memory in memories:
        print("-", memory)
else:
    print("No matching memories found.")
