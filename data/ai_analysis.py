# AI Decision Analysis

def analyze_decision(request, memories):

    decision = request.decision
    context = request.context
    options = request.options

    analysis = {
        "decision": decision,
        "context": context,
        "options": options,
        "previous_memories": memories,
        "suggestion": "",
        "reason": ""
    }

    if memories:
        analysis["suggestion"] = (
            "Consider your previous experiences "
            "before making this decision."
        )

        analysis["reason"] = (
            "Previous related memories were found."
        )

    else:
        analysis["suggestion"] = (
            "Gather more information before deciding."
        )

        analysis["reason"] = (
            "No previous related memories were found."
        )

    return analysis