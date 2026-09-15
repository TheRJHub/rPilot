# Task 1: Introduction to Generative AI — Problem Definition & Architecture

**Project Name:** Recruitment Flow  
**Feature Name:** rPilot (Conversational Candidate Search & Pipeline Assistant)  
**Developer:** Rajat Das  
**Environment:** Localhost Prototype  

---

## 1. Problem Statement

In our recruitment platform (**Recruitment Flow**), candidates go through multiple stages: resume screening, an automated L1 VoiceBot call, an L2 technical simulation, and human interviews. 

Right now, recruiters face everyday operational friction:
* To find candidates, they have to manually toggle 4 to 6 different dropdowns (role, hiring stage, L1 status, notice period, tech stack).
* Checking why a candidate is delayed or rejected requires opening each candidate card individually.
* When hiring managers ask quick questions like *"How many Python candidates passed L1 and are ready for L2?"*, recruiters have to manually scan and count records across screens.

**The goal of rPilot:** Provide an intuitive search bar and voice assistant inside the dashboard. A recruiter can type or speak in everyday English, get an instant summary, and watch the dashboard cards automatically filter to the relevant candidates.

---

## 2. Who is this for? (Target Users)

1. **Technical Recruiters & Sourcers:** Need to quickly pull up qualified candidates without wrestling with multiple UI filters.
2. **Hiring Managers:** Want fast, high-level answers on pipeline health and candidate counts before team syncs.
3. **Recruitment Ops:** Need to spot bottlenecks (e.g., candidates stuck waiting for L2) without downloading spreadsheets.

---

## 3. Inputs & Outputs

### User Input
* Free-form text query or speech input from the recruiter in plain English.
* *Examples:*
  * *"Show me all Python devs who cleared L1 screening."*
  * *"Find React candidates with at least 3 years experience who can join in 30 days."*
  * *"How many candidates are waiting for L2 simulation?"*

### System Outputs
1. **Structured Filter Payload (JSON):**  
   Extracted filter criteria sent directly to the React dashboard state:
   ```json
   {
     "role": "Python Developer",
     "min_experience": 3,
     "l1_status": "passed",
     "current_stage": "L2_Simulation"
   }
   ```
2. **Natural Language Summary:**  
   A direct, 1–2 sentence friendly explanation displayed in the chat widget:  
   *"Found 3 Python candidates who cleared L1 screening and are waiting for L2 simulation."*
3. **Dashboard State Update:**  
   The candidate list on screen instantly updates to highlight and show only matching candidates.

---

## 4. The AI Boundary (What GenAI Does vs. What Normal Code Does)

To keep the system reliable and avoid mistakes, we draw a strict line between generative AI tasks and deterministic code:

| Component | Responsibility | Why |
|---|---|---|
| **GenAI (LLM + Embeddings)** | • Understands recruiter intent, slang, and synonyms (e.g. "React dev" = "Frontend Engineer").<br>• Extracts structured filters (`role`, `l1_status`, `skills`).<br>• Semantic search over candidate skills and notes.<br>• Drafts a polite, human-readable summary. | LLMs excel at language ambiguity, fuzzy skill matching, and synthesis. |
| **Deterministic Code (FastAPI + React + DB)** | • Runs the database queries and local candidate filtering.<br>• Renders UI cards and pipeline columns in React.<br>• Enforces user permissions and candidate status rules.<br>• Never allows the AI to reject candidates or update DB records directly. | Predictable, secure, and zero hallucination risk on candidate data. |

---

## 5. Success Criteria

* **Intent Accuracy:** $\ge 90\%$ on everyday recruiter phrasing (roles, stages, experience, status).
* **Speed / Latency:** Under 2 seconds end-to-end on localhost.
* **Zero Hallucination:** The model must only summarize candidates that actually exist in the retrieved data. If no candidates match, it clearly states *"0 candidates found"* rather than making up names or numbers.

---

## 6. High-Level Architecture Diagram

```text
 ┌────────────────────────────────────────────────────────────────────────┐
 │                    Recruitment Flow Dashboard                          │
 │         [ 🔍 Search / 🎙️ Voice ]: "Show Python devs who cleared L1"    │
 └───────────────────────────────────┬────────────────────────────────────┘
                                     │ Query Text
                                     ▼
 ┌────────────────────────────────────────────────────────────────────────┐
 │                       rPilot AI Backend Engine                         │
 │                                                                        │
 │   1. Intent & Filter Extractor (LLM Prompt)                           │
 │      -> Extracts: { role: "Python", l1_status: "passed" }              │
 │                                   │                                    │
 │                                   ▼                                    │
 │   2. Semantic Matcher / In-Memory Retriever                            │
 │      -> Vector similarity match on candidate profiles & skills         │
 │                                   │                                    │
 │                                   ▼                                    │
 │   3. Response Generator                                                │
 │      -> Combines top matches into a natural 1-sentence answer          │
 └───────────────────────────────────┬────────────────────────────────────┘
                                     │
             ┌───────────────────────┴───────────────────────┐
             │ JSON Filter Payload                           │ Conversational Text
             ▼                                               ▼
 ┌───────────────────────────────────────┐   ┌────────────────────────────┐
 │         React Dashboard Action        │   │        rPilot Chat UI      │
 │ • Filters candidate cards on screen   │   │ "Found 3 Python developers │
 │ • Highlights matching pipeline stages │   │  who passed L1 screening." │
 └───────────────────────────────────────┘   └────────────────────────────┘
```

---

## 7. Small Realistic Slice for Implementation

For our localhost prototype, we are implementing an **in-memory candidate query engine**:
* **Dataset:** 8 realistic candidate records with diverse stages (Sourcing, L1 Passed, L1 Failed, L2 Simulation, Offer), various tech stacks (Python, React, Node, DevOps), and experience levels.
* **Functionality:** 
  1. Recruiter enters a free-form search query.
  2. The query is parsed into structured parameters and compared semantically against candidate profiles.
  3. The local system returns matching candidate IDs alongside a concise summary to power the dashboard view.
