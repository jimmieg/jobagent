# CareerFit 🎯
### AI-Powered Job Application Strategy Agent
**CPSC 491 — Capstone Project | Jimmie Gilmer III | California State University, Fullerton**

---

## What is CareerFit?

CareerFit is a full-stack web application that analyzes a user's resume against a job description and recommends the most effective next step. Rather than blindly applying to positions, users get a clear, explainable strategy backed by NLP and rule-based AI reasoning.

**Four possible recommendations:**
| Score | Recommendation |
|-------|---------------|
| 85%+ | Apply Immediately |
| 60–84% | Revise Resume |
| 40–59% | Acquire Skills |
| Below 40% | Skip Application |

---

## Features

- Upload resume as a PDF — text is extracted automatically
- Search real job listings via the Adzuna API by title and location, or paste any job description directly into the textarea
- Thin description detection — warns users when a listing is too vague for reliable scoring
- Three-agent AI pipeline: Extractor → Matcher → Strategist
- Description enrichment layer — injects role-specific hard skills when Adzuna returns truncated listings
- Animated skill match score, experience gap analysis, skills breakdown
- History page showing all past analyses
- All results persisted to SQLite database

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python 3.12, FastAPI, Uvicorn |
| NLP | spaCy 3.7 (en_core_web_sm) |
| ML | scikit-learn (TF-IDF, cosine similarity) |
| PDF Extraction | pdfplumber |
| Database ORM | SQLAlchemy 2.0 |
| Database | SQLite |
| HTTP Client | httpx (async) |
| Frontend | React 19, Next.js 16 |
| Styling | Tailwind CSS + inline styles |
| Job Listings API | Adzuna |
| Dev tooling | concurrently (run both servers with one command) |

---

## Project Structure

```
job-agent/
├── backend/
│   ├── main.py                    # FastAPI entry point
│   ├── requirements.txt
│   ├── .env                       # Adzuna API credentials (not committed)
│   ├── agents/
│   │   ├── parser_agent.py        # Agent 1 — Extractor + Enrichment
│   │   ├── analyzer_agent.py      # Agent 2 — Matcher (blended scoring)
│   │   └── strategy_agent.py      # Agent 3 — Strategist + Safety cap
│   ├── models/
│   │   └── database.py            # SQLAlchemy models + DB setup
│   ├── routes/
│   │   ├── analyze.py             # POST /api/analyze
│   │   └── jobs.py                # GET /api/jobs (Adzuna proxy)
│   └── utils/
│       └── pdf_extractor.py       # PDF text extraction
└── frontend/
    ├── package.json
    └── src/
        └── pages/
            ├── index.js           # Main analysis page
            └── history.js         # Analysis history page
```

---

## Setup Instructions

### Prerequisites
- Python 3.10 or higher
- Node.js v18 or higher
- An Adzuna API account (free at developer.adzuna.com)

---

### Quick Start (recommended)

After completing the backend and frontend setup below, you can run both servers with a single command from the frontend folder:

```bash
cd job-agent/frontend
npm run dev:all
```

This starts FastAPI on `http://localhost:8000` and Next.js on `http://localhost:3000` simultaneously. Press Ctrl+C to stop both.

---

### Backend Setup

```bash
# 1. Navigate to backend folder
cd job-agent/backend

# 2. Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Download spaCy language model
python3 -m spacy download en_core_web_sm

# 5. Create .env file with your Adzuna credentials
echo "ADZUNA_APP_ID=your_app_id" > .env
echo "ADZUNA_API_KEY=your_api_key" >> .env

# 6. Start the backend server (or use npm run dev:all from frontend)
uvicorn main:app --reload --port 8000
```

Backend runs at: `http://localhost:8000`  
Interactive API docs: `http://localhost:8000/docs`

---

### Frontend Setup

```bash
# 1. Navigate to frontend folder
cd job-agent/frontend

# 2. Install dependencies
npm install

# 3. Start both servers together (recommended)
npm run dev:all

# Or start frontend only
npm run dev
```

Frontend runs at: `http://localhost:3000`

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/analyze` | Upload resume PDF + job description + job title → full analysis |
| GET | `/api/analyses` | List all past analyses |
| GET | `/api/jobs?title=X&location=Y` | Search live job listings via Adzuna |
| GET | `/health` | Health check |

### POST /api/analyze
Accepts `multipart/form-data`:
- `resume` — PDF file
- `job_description` - Job descriptions can be sourced from the Adzuna search integration or pasted directly from any external source
- `job_title` — job title string (sent separately from Adzuna selection for accurate enrichment)

### GET /api/jobs
Returns job listings with two additional fields:
- `word_count` — number of words in the description
- `description_quality` — `"ok"` (80+ words) or `"thin"` (under 80 words)

---

## How the Three Agents Work

### Agent 1 — Extractor (`parser_agent.py`)
Converts raw unstructured text into structured data. Extracts skills using a 100+ keyword bank organized across nine industries (tech, data, AI/ML, finance, marketing, sales, HR, healthcare, legal). Detects experience years using regex patterns and date range parsing, identifies education level by scanning for keywords in priority order, and splits job skills into required vs. preferred categories.

**Enrichment layer:** Adzuna's API returns truncated job descriptions by design. When a description is under 80 words or contains fewer than 3 non-generic skills, the agent detects it as "thin" and injects a role-specific hard-skill profile based on the job title before scoring runs. This prevents generic soft skills like "communication" and "leadership" from inflating match scores.

**Generic skill filtering:** A set of soft skills that appear on almost every resume (`communication`, `leadership`, `teamwork`, etc.) are tracked separately and excluded from enrichment matching to prevent false positives.

### Agent 2 — Matcher (`analyzer_agent.py`)
Produces a blended final score using three components:

- **Skill match score** — weighted keyword intersection (required 80%, preferred 20%)
- **Cosine similarity** — TF-IDF based semantic text alignment between resume and job description
- **Blended score** — `0.6 × skill_match + 0.4 × cosine_similarity`
- **Generic skill penalty** — if the job's required skills are more than 60% generic soft skills, the score is scaled down (up to 0.55× at 100% generic)
- **Experience gap** — signed value showing years over/under the stated requirement

### Agent 3 — Strategist (`strategy_agent.py`)
Applies a configurable decision tree to the blended score and generates a plain-English explanation and tailored action items.

**Safety cap:** If the description was flagged as thin and no enrichment profile was found for the job title, "Apply Immediately" is capped to "Revise Resume" and a confidence warning is returned to the frontend.

**Strong match override:** If the raw skill match score is ≥ 95% but the blended score falls below the Apply threshold due to a low cosine on a thin description, the recommendation is upgraded to "Apply Immediately" — trusting the skill match over the weak cosine signal.

---

## Scoring & Thresholds

Edit `THRESHOLDS` in `backend/agents/strategy_agent.py`:

```python
THRESHOLDS = {
    "apply": 85.0,     # score >= this → Apply Immediately
    "revise": 60.0,    # score >= this → Revise Resume
    "acquire": 30.0,   # score >= this → Acquire Skills
                       # below acquire → Skip Application
}
```

---

## Known Limitations & Future Work

- **Adzuna truncation:** Adzuna returns truncated descriptions by design. The enrichment layer mitigates this but cannot fully replace a complete job description. Users can paste additional details from the employer's site directly into the textarea.
- **Static skill bank:** Skills are currently hardcoded. A future version would integrate the EMSI Lightcast skills taxonomy API for dynamic, maintained skill coverage across all industries.
- **Resume rewrite suggestions:** A future Agent 4 could generate specific bullet point rewrites to close the gap between a resume and a target role.
- **OAuth / user accounts:** Currently stateless per session. A user account system would allow tracking progress over time.

---

## Environment Variables

Create a `.env` file in the `backend/` directory:

```
ADZUNA_APP_ID=your_app_id_here
ADZUNA_API_KEY=your_api_key_here
```

Never commit this file. It is listed in `.gitignore`.

---