# rPilot

> 🚧 **Work in progress.** The API skeleton and the LangGraph pipeline work; the LLM and semantic-search steps are not built yet.

**A conversational recruiter assistant: ask about your candidate pipeline in plain English and get the matching candidates plus a short summary.**

Example: *"Show me all Python devs who cleared L1 screening"* → `{ "skills": ["python"], "l1_status": "passed" }` → 3 candidates → *"Found 3 candidates: Aarav Mehta, Ananya Rao, Meera Nair."*

rPilot is meant to sit inside the **Recruitment Flow** dashboard and replace the 4 to 6 filter dropdowns recruiters toggle today. The full problem statement, users and success criteria are in [task1.md](task1.md).

## Architecture

```
 Recruiter query ("Python devs who cleared L1")
        │  POST /api/query
        ▼
 ┌──────────────────────────── LangGraph ─────────────────────────────┐
 │                                                                    │
 │  extract_filters ──▶ retrieve ──▶ summarize                         │
 │  (intent → JSON      (deterministic   (answer built only from      │
 │   filters)            filtering)       retrieved candidates)       │
 │                                                                    │
 └────────────────────────────────────────────────────────────────────┘
        │
        ▼
 { filters, candidate_ids, candidates, summary }
        │                              │
        ▼                              ▼
 Dashboard filters its cards     Chat widget shows the summary
```

**Where the AI stops:** the LLM only interprets the query and words the answer. Filtering, permissions and data stay in normal code, so the model can never invent or change a candidate.

| Node | Today | Next |
|---|---|---|
| `extract_filters` | Regex rules + synonym table | LLM with structured output (Pydantic schema) |
| `retrieve` | Filters an in-memory list of 8 candidates | Vector search on skills/notes + database queries |
| `summarize` | Template sentence | LLM summary based only on the retrieved data |

## Tech stack

Python 3.11+ · FastAPI · LangGraph · Pydantic v2 · Uvicorn · pytest

## Setup

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open **http://localhost:8000/docs** for the interactive API docs, or:

```bash
curl -X POST http://localhost:8000/api/query \
  -H "Content-Type: application/json" \
  -d '{"query": "How many candidates are waiting for L2 simulation?"}'
```

Run the tests:

```bash
pytest
```

## Project layout

```
app/
  main.py    FastAPI app: GET /health, POST /api/query
  graph.py   LangGraph pipeline: extract_filters → retrieve → summarize
  data.py    In-memory sample candidates
tests/
  test_query.py
task1.md     Problem definition and architecture
```

## Roadmap

- [x] FastAPI + LangGraph skeleton with a working end-to-end query
- [ ] LLM-based filter extraction with structured output and a fallback to the rules
- [ ] Embeddings + vector store for semantic skill matching (e.g. "frontend dev" ≈ React)
- [ ] Load candidates from the Recruitment Flow database instead of `data.py`
- [ ] Evaluation set to measure intent accuracy (target: ≥ 90%) and latency (< 2 s)
- [ ] React chat widget that applies the returned filters to the dashboard
- [ ] Voice input
