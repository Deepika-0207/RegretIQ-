
from hindsight_memory import store_decision_experience

store_decision_experience(
    decision="Customer-support staffing was reduced by 15%.",

    objective="Reduce operating expenses.",

    outcome="Average resolution time increased.",

    lesson=(
        "Reducing staffing without first improving "
        "automation may negatively affect service performance."
    ),

    source="Synthetic demonstration data"
)

print("Business decision recorded!")
