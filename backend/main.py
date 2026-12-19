import logging
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, field_validator

from backend.ai_analysis import AnalysisError, analyze_decision
from backend.database import (
    get_decision,
    get_decisions,
    save_analysis,
    save_decision,
    save_outcome,
)
from backend.hindsight_memory import retrieve_memories, store_experience

logger = logging.getLogger("regretlab")

FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"

app = FastAPI(title="RegretLab API")

# Allow the frontend from localhost / 127.0.0.1 on ANY port
# (Live Server, python -m http.server, the built-in /app route, ...).
app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=r"^https?://(localhost|127\.0\.0\.1)(:\d+)?$",
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------- Request models ----------

class DecisionRequest(BaseModel):
    decision: str
    context: Optional[str] = None
    options: Optional[list[str]] = None
    decision_id: Optional[int] = None  # lets /analyze attach the result to a saved decision

    @field_validator("decision")
    @classmethod
    def decision_not_blank(cls, value):
        value = value.strip()
        if not value:
            raise ValueError("Decision text is required")
        return value


class OutcomeRequest(BaseModel):
    decision_id: int
    actual_action: Optional[str] = None
    actual_outcome: Optional[str] = None
    outcome: Optional[str] = None
    went_well: Optional[str] = None
    went_wrong: Optional[str] = None
    lessons_learned: Optional[str] = None
    notes: Optional[str] = None
    regret_score: Optional[float] = Field(default=None, ge=0, le=10)


# ---------- Routes ----------

@app.get("/health")
def health():
    return {"status": "running", "message": "RegretLab backend is working"}


@app.get("/decisions")
def get_all_decisions():
    try:
        return {"success": True, "decisions": get_decisions()}
    except Exception as e:
        logger.exception("Could not load decisions")
        raise HTTPException(status_code=500, detail=f"Database error: {e}")


@app.post("/decisions")
def create_decision(request: DecisionRequest):
    try:
        result = save_decision(request.model_dump())
        return {
            "success": True,
            "message": "Decision saved successfully",
            "data": result,
        }
    except Exception as e:
        logger.exception("Could not save decision")
        raise HTTPException(status_code=500, detail=f"Unable to save decision: {e}")


@app.post("/analyze")
def analyze(request: DecisionRequest):
    """Recall similar past experiences (Hindsight), then analyse with Groq."""
    memory_query = (
        f"Business decision: {request.decision}\n"
        f"Context: {request.context or 'Not provided'}\n"
        f"Available options: {request.options or []}"
    )

    # Memory is a bonus, not a requirement: if Hindsight is down or not
    # configured, still produce an analysis (the AI is told no history exists).
    memories, memory_warning = [], None
    try:
        memories = retrieve_memories(memory_query)
    except Exception as e:
        logger.warning("Hindsight recall failed: %s", e)
        memory_warning = f"Past experiences could not be loaded: {e}"

    decision_for_ai = request.model_dump(exclude={"decision_id"}, exclude_none=True)

    try:
        analysis = analyze_decision(decision_for_ai, memories)
    except AnalysisError as e:
        logger.error("AI analysis failed: %s", e)
        raise HTTPException(status_code=502, detail=str(e))
    except Exception as e:
        logger.exception("Unexpected analysis error")
        raise HTTPException(status_code=500, detail=f"AI analysis failed: {e}")

    if request.decision_id is not None:
        try:
            save_analysis(request.decision_id, analysis, memories)
        except Exception:
            logger.exception("Could not store analysis for decision %s", request.decision_id)

    return {
        "success": True,
        "memories_used": memories,
        "memory_warning": memory_warning,
        "analysis": analysis,
    }


@app.post("/outcomes")
def submit_outcome(request: OutcomeRequest):
    decision = get_decision(request.decision_id)

    if decision is None:
        raise HTTPException(status_code=404, detail="Decision not found")

    actual_outcome = (request.actual_outcome or request.outcome or "").strip()

    if not actual_outcome:
        raise HTTPException(status_code=400, detail="Actual outcome is required")

    outcome_data = request.model_dump()
    outcome_data["actual_outcome"] = actual_outcome

    try:
        saved_outcome = save_outcome(outcome_data)
    except Exception as e:
        logger.exception("Could not save outcome")
        raise HTTPException(status_code=500, detail=f"Unable to submit outcome: {e}")

    regret = (
        f"{request.regret_score}/10" if request.regret_score is not None else "Not recorded"
    )

    experience_text = f"""
Business decision: {decision["decision_text"]}

Context: {decision.get("context") or "Not recorded"}

Actual action taken: {request.actual_action or "Not separately recorded"}

Actual outcome: {actual_outcome}

What went well: {request.went_well or "Not recorded"}

What went wrong: {request.went_wrong or "Not recorded"}

Lessons learned: {request.lessons_learned or "Not recorded"}

Regret score: {regret}

Additional notes: {request.notes or "None"}

Source: Recorded RegretLab business outcome.
"""

    try:
        store_experience(experience_text)
        memory_saved, memory_message = True, "Experience stored in Hindsight."
    except Exception as memory_error:
        logger.warning("Hindsight store failed: %s", memory_error)
        memory_saved, memory_message = False, str(memory_error)

    return {
        "success": True,
        "message": "Outcome saved in database.",
        "outcome": saved_outcome,
        "memory_saved": memory_saved,
        "memory_message": memory_message,
    }


# ---------- Frontend (served by the backend, so no CORS or port juggling) ----------

@app.get("/", include_in_schema=False)
def home():
    return RedirectResponse(url="/app/")


if FRONTEND_DIR.is_dir():
    app.mount("/app", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")
