# RegretLab

Record a business decision, get an AI analysis based on your own past experiences,
then record what actually happened so future analyses get smarter.

- **Backend:** FastAPI + SQLite
- **Memory:** [Hindsight](https://hindsight.vectorize.io) (remembers past outcomes)
- **AI:** Groq (`openai/gpt-oss-120b` by default)
- **Frontend:** plain HTML/CSS/JS, served by the backend

## Setup

```bash
pip install -r requirements.txt
```

Create `backend/.env` (see `.env.example`):

```
GROQ_API_KEY=...
HINDSIGHT_API_KEY=...
HINDSIGHT_BASE_URL=...
HINDSIGHT_BANK_ID=...
```

## Run

From the project root (the folder containing `backend/`):

```bash
uvicorn backend.main:app --reload
```

Open **http://127.0.0.1:8000** — the backend serves the dashboard itself.
(Opening `frontend/index.html` with VS Code Live Server on any port also works.)

## How it behaves

- If Hindsight is down or not configured, analysis still runs (without past experiences)
  and the page tells you so. Outcomes are still saved to the database.
- Each analysis is stored with its decision, so the dashboard's *Risks identified* and
  *Lessons remembered* counters are real.
- Retrying after a failed analysis does not create a duplicate decision.

## Tests

```bash
pip install -r requirements-dev.txt
pytest                      # offline: external services are mocked, uses a temp database
python -m scripts.live_check   # optional: tests your real Groq + Hindsight keys
```

## Project layout

```
backend/    API, database, Hindsight + Groq integration
frontend/   dashboard (index.html) and new-decision page (decision.html)
data/       regret_lab.db (your SQLite database)
tests/      automated tests
scripts/    live_check.py
legacy/     old duplicate/ad-hoc files from before the cleanup (safe to delete)
```
