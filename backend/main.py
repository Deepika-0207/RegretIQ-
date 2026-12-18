
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional
from fastapi.middleware.cors import CORSMiddleware

# Database functions
from backend.database import (
    save_decision,
    get_decisions,
    get_decision,
    save_outcome
)

# Hindsight memory functions
from backend.hindsight_memory import (
    retrieve_memories,
    store_experience
)

# Groq AI analysis
from backend.ai_analysis import analyze_decision


app = FastAPI(title="RegretIQ API")

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500",
        "http://127.0.0.1:5501",
        "http://localhost:5501"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Request models
class DecisionRequest(BaseModel):
    decision: str
    context: Optional[str] = None
    options: Optional[list[str]] = None



class OutcomeRequest(BaseModel):
    decision_id: int
    actual_action: Optional[str] = None
    actual_outcome: Optional[str] = None
    outcome: Optional[str] = None
    went_well: Optional[str] = None
    went_wrong: Optional[str] = None
    lessons_learned: Optional[str] = None
    notes: Optional[str] = None


# Health check
@app.get("/health")
def health():
    return {
        "status": "running",
        "message": "RegretIQ Backend is working"
    }


# Get all decisions
@app.get("/decisions")
def get_all_decisions():
    try:
        decisions = get_decisions()
        return {
            "success": True,
            "decisions": decisions
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Database error: {str(e)}"
        )


# Save a decision
@app.post("/decisions")
def create_decision(request: DecisionRequest):
    try:
        result = save_decision(request.model_dump())

        return {
            "success": True,
            "message": "Decision saved successfully",
            "data": result
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Unable to save decision: {str(e)}"
        )


# Analyze a decision using Hindsight + Groq
@app.post("/analyze")
def analyze(request: DecisionRequest):
    try:
        # Build a query using the decision details
        memory_query = f"""
        Business decision: {request.decision}
        Context: {request.context or 'Not provided'}
        Available options: {request.options or []}
        """

        # Retrieve relevant past experiences
        memories = retrieve_memories(memory_query)

        # Send decision and memories to Groq
        result = analyze_decision(
            request.model_dump(),
            memories
        )

        return {
            "success": True,
            "memories_used": memories,
            "analysis": result
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"AI analysis failed: {str(e)}"
        )


# Submit actual outcome

@app.post("/outcomes")
def submit_outcome(request: OutcomeRequest):
    try:
        decision = get_decision(request.decision_id)

        if decision is None:
            raise HTTPException(
                status_code=404,
                detail="Decision not found"
            )

        actual_outcome = (
            request.actual_outcome
            or request.outcome
        )

        if not actual_outcome or not actual_outcome.strip():
            raise HTTPException(
                status_code=400,
                detail="Actual outcome is required"
            )

        outcome_data = request.model_dump()
        outcome_data["actual_outcome"] = actual_outcome

        # Save structured outcome in SQLite
        saved_outcome = save_outcome(outcome_data)

        decision_description = (
            decision.get("decision_text")
            or decision.get("decision")
            or str(decision)
        )

        # Build a structured business experience for Hindsight
        experience_text = f"""
Business decision: {decision_description}

Actual action taken: {request.actual_action or 'Not separately recorded'}

Actual outcome: {actual_outcome}

What went well: {request.went_well or 'Not recorded'}

What went wrong: {request.went_wrong or 'Not recorded'}

Lessons learned: {request.lessons_learned or 'Not recorded'}

Additional notes: {request.notes or 'None'}

Source: Recorded RegretIQ business outcome.
"""

        try:
            store_experience(experience_text)
            memory_saved = True
            memory_message = "Experience stored in Hindsight."

        except Exception as memory_error:
            memory_saved = False
            memory_message = str(memory_error)

        return {
            "success": True,
            "message": "Outcome saved in database.",
            "outcome": saved_outcome,
            "memory_saved": memory_saved,
            "memory_message": memory_message
        }

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Unable to submit outcome: {str(e)}"
        )

# Root route
@app.get("/")
def home():
    return {
        "message": "Welcome to RegretIQ API",
        "status": "active"
    }
