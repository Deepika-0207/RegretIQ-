from database import get_all_decisions, get_all_outcomes

print("========== ALL DECISIONS ==========")

decisions = get_all_decisions()

for decision in decisions:
    print(decision)

print("\n========== ALL OUTCOMES ==========")

outcomes = get_all_outcomes()

for outcome in outcomes:
    print(outcome)

print("\n========== TOTAL RECORDS ==========")
print("Total decisions:", len(decisions))
print("Total outcomes:", len(outcomes))