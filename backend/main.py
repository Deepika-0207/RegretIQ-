from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional, Any
from fastapi.middleware.cors import CORSMiddleware 
app = FastAPI(title="RegretLab API")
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
# Import Person 4's database functions
from backend.database import (
    save_decision,
    get_decisions,
    get_decision,
    save_outcome
)

# Import Person 5's memory functions
from backend.hindsight_memory import (
    retrieve_memories,
    store_experience
)

# Import Person 6's AI analysis function
from backend.ai_analysis import analyze_decision


# Create FastAPI application
app = FastAPI(title="RegretLab API")


# -------------------------------
# PYDANTIC REQUEST MODELS
# -------------------------------

class DecisionRequest(BaseModel):
    decision: str
    context: Optional[str] = None
    options: Optional[list[str]] = None


class OutcomeRequest(BaseModel):
    decision_id: int
    outcome: str
    notes: Optional[str] = None


# -------------------------------
# STEP 1: HEALTH CHECK
# -------------------------------

@app.get("/health")
def health():
    return {
        "status": "running",
        "message": "RegretLab Backend is working"
    }


# -------------------------------
# STEP 2: GET ALL DECISIONS
# -------------------------------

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


# -------------------------------
# STEP 3: SAVE A NEW DECISION
# -------------------------------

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


# -------------------------------
# STEP 4: AI DECISION ANALYSIS
# -------------------------------

@app.post("/analyze")

@app.post("/analyze")
def analyze(request: DecisionRequest):

    try:
        # Temporarily skip Hindsight
        memories = []

        # Use Groq AI to analyze the decision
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


# -------------------------------
# STEP 5: SUBMIT ACTUAL OUTCOME
# -------------------------------

@app.post("/outcomes")
def submit_outcome(request: OutcomeRequest):

    try:
        # Validate decision ID
        decision = get_decision(request.decision_id)

        if decision is None:
            raise HTTPException(
                status_code=404,
                detail="Decision not found"
            )

        # Save actual outcome in database
        saved_outcome = save_outcome(
            request.model_dump()
        )

        # Format experience as a meaningful memory
        experience = {
            "decision_id": request.decision_id,
            "decision": decision,
            "actual_outcome": request.outcome,
            "notes": request.notes
        }

        # Store experience in Hindsight Memory
        memory_result = store_experience(experience)

        return {
            "success": True,
            "message": "Outcome saved successfully",
            "outcome": saved_outcome,
            "memory": memory_result
        }

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Unable to submit outcome: {str(e)}"
        )


# -------------------------------
# ROOT ROUTE
# -------------------------------

@app.get("/")
def home():
    return {
        "message": "Welcome to RegretLab API",
        "status": "active"
    }

import os
from pathlib import Path
from dotenv import load_dotenv
from hindsight_client import Hindsight

# Load environment variables
BACKEND_DIR = Path(__file__).resolve().parent
load_dotenv(BACKEND_DIR / ".env")

# Get credentials
API_KEY = os.getenv("HINDSIGHT_API_KEY")

BASE_URL = os.getenv(
    "HINDSIGHT_BASE_URL",
    "https://api.hindsight.ai"
)

BANK_ID = os.getenv("HINDSIGHT_BANK_ID")

# Validate configuration
if not API_KEY:
    raise ValueError("API key is missing")

if not BANK_ID:
    raise ValueError("Bank ID is missing")

# Connect to Hindsight
client = Hindsight(
    base_url=BASE_URL,
    api_key=API_KEY
)