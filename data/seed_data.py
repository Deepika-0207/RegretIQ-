from database import (
    add_decision,
    add_outcome,
    get_all_decisions
)

# Four synthetic historical business records
historical_records = [
    {
        "decision": "Increase product price",
        "context": "The company wanted to increase revenue.",
        "expected": "Profit would increase.",
        "decision_date": "2025-01-10",
        "actual": "Sales decreased after the price increase.",
        "outcome_date": "2025-02-10",
        "regret": 7.5,
        "notes": "The price increase was too high."
    },
    {
        "decision": "Increase marketing budget",
        "context": "The company wanted more customers.",
        "expected": "Customer numbers would increase.",
        "decision_date": "2025-03-05",
        "actual": "Customer numbers increased.",
        "outcome_date": "2025-04-05",
        "regret": 2.0,
        "notes": "The marketing campaign was successful."
    },
    {
        "decision": "Open a new store",
        "context": "The company wanted to expand its business.",
        "expected": "Sales and profit would increase.",
        "decision_date": "2025-05-01",
        "actual": "The store had low customer traffic.",
        "outcome_date": "2025-07-01",
        "regret": 8.5,
        "notes": "The location was not suitable."
    },
    {
        "decision": "Hire additional employees",
        "context": "The company wanted to improve productivity.",
        "expected": "Work would be completed faster.",
        "decision_date": "2025-08-10",
        "actual": "Productivity improved.",
        "outcome_date": "2025-09-10",
        "regret": 1.5,
        "notes": "Hiring additional employees was beneficial."
    }
]

# Prevent duplicate insertion if the script is run again
existing_decisions = get_all_decisions()
existing_texts = {row[1] for row in existing_decisions}

for record in historical_records:

    if record["decision"] in existing_texts:
        print("Already exists:", record["decision"])
        continue

    decision_id = add_decision(
        record["decision"],
        record["context"],
        record["expected"],
        record["decision_date"]
    )

    add_outcome(
        decision_id,
        record["actual"],
        record["outcome_date"],
        record["regret"],
        record["notes"]
    )

    print("Historical record added:", record["decision"])

print("\nHistorical data insertion completed!")