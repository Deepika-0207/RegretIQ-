from database import (
    add_decision,
    get_decision,
    get_all_decisions,
    add_outcome,
    get_outcomes_for_decision,
    get_all_outcomes
)

# Test 1: Add a decision
decision_id = add_decision(
    "Increase product price",
    "Sales are decreasing",
    "Profit will increase",
    "2026-12-17"
)

print("Decision added:", decision_id)

# Test 2: Get one decision
print("One decision:", get_decision(decision_id))

# Test 3: Get all decisions
print("All decisions:", get_all_decisions())

# Test 4: Add an outcome
outcome_id = add_outcome(
    decision_id,
    "Sales decreased after price increase",
    "2026-12-20",
    7.5,
    "Price increase was too high"
)
from database import get_connection

conn = get_connection()

result = conn.execute(
    "PRAGMA foreign_keys"
).fetchone()

print("Foreign key status:", result[0])

conn.close()

print("Outcome added:", outcome_id)

# Test 5: Get outcomes for one decision
print("Decision outcomes:",
      get_outcomes_for_decision(decision_id))

# Test 6: Get all outcomes
print("All outcomes:", get_all_outcomes())

print("All six functions tested successfully!")