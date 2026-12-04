"""rPilot query pipeline as a LangGraph state graph.

    extract_filters  ->  retrieve  ->  summarize

* extract_filters: turn the recruiter's free-form query into structured filters.
  Uses simple rules for now; swap in an LLM with structured output later.
* retrieve: deterministic filtering over the candidate data (no AI here, so no
  hallucinated candidates).
* summarize: build a short answer from the matched candidates only.
"""

from __future__ import annotations

import re
from typing import Any, TypedDict

from langgraph.graph import END, START, StateGraph

from app.data import CANDIDATES, Candidate


class Filters(TypedDict, total=False):
    skills: list[str]
    min_experience: float
    max_notice_days: int
    l1_status: str
    current_stage: str


class PilotState(TypedDict, total=False):
    query: str
    filters: Filters
    matches: list[Candidate]
    summary: str


# Synonyms the rule-based extractor understands. An LLM would replace this table.
SKILL_ALIASES: dict[str, str] = {
    "python": "python", "django": "django", "fastapi": "fastapi", "langgraph": "langgraph",
    "react": "react", "frontend": "react", "front-end": "react",
    "node": "node", "nodejs": "node", "node.js": "node",
    "devops": "docker", "docker": "docker", "kubernetes": "kubernetes", "k8s": "kubernetes", "aws": "aws",
}

STAGE_ALIASES: dict[str, str] = {
    "l2": "L2_Simulation", "simulation": "L2_Simulation",
    "interview": "Interview", "offer": "Offer", "sourcing": "Sourcing",
    "rejected": "Rejected", "screening": "L1_Screening",
}


def extract_filters(state: PilotState) -> PilotState:
    """Rule-based intent extraction. TODO: replace with an LLM structured-output call."""
    q = state["query"].lower()
    filters: Filters = {}

    skills = sorted({canon for word, canon in SKILL_ALIASES.items() if re.search(rf"\b{re.escape(word)}\b", q)})
    if skills:
        filters["skills"] = skills

    if m := re.search(r"(\d+(?:\.\d+)?)\+?\s*(?:years?|yrs?)", q):
        filters["min_experience"] = float(m.group(1))

    if m := re.search(r"(?:join|notice)[^\d]*(\d+)\s*days?", q):
        filters["max_notice_days"] = int(m.group(1))

    if re.search(r"\b(cleared|passed)\s+l1\b|\bl1\s+(cleared|passed)\b", q):
        filters["l1_status"] = "passed"
    elif re.search(r"\bfailed\s+l1\b|\bl1\s+failed\b", q):
        filters["l1_status"] = "failed"

    if re.search(r"\b(waiting|ready)\s+for\s+l2\b", q):
        filters["current_stage"] = "L2_Simulation"
    else:
        for word, stage in STAGE_ALIASES.items():
            # "cleared L1 screening" is an L1 result, not the screening stage.
            if word == "screening" and "l1_status" in filters:
                continue
            if re.search(rf"\b{word}\b", q):
                filters["current_stage"] = stage
                break

    return {"filters": filters}


def _matches(c: Candidate, f: Filters) -> bool:
    if "skills" in f and not any(s in c["skills"] for s in f["skills"]):
        return False
    if "min_experience" in f and c["experience_years"] < f["min_experience"]:
        return False
    if "max_notice_days" in f and c["notice_period_days"] > f["max_notice_days"]:
        return False
    if "l1_status" in f and c["l1_status"] != f["l1_status"]:
        return False
    if "current_stage" in f and c["current_stage"] != f["current_stage"]:
        return False
    return True


def retrieve(state: PilotState) -> PilotState:
    """Deterministic filtering. TODO: add semantic (vector) matching on skills and notes."""
    f = state.get("filters", {})
    return {"matches": [c for c in CANDIDATES if _matches(c, f)]}


def summarize(state: PilotState) -> PilotState:
    """Summary built only from retrieved candidates, so it never invents names or numbers."""
    matches = state.get("matches", [])
    if not matches:
        return {"summary": "0 candidates found for that query."}
    names = ", ".join(c["name"] for c in matches[:5])
    more = f" and {len(matches) - 5} more" if len(matches) > 5 else ""
    noun = "candidate" if len(matches) == 1 else "candidates"
    return {"summary": f"Found {len(matches)} {noun}: {names}{more}."}


def build_graph():
    g = StateGraph(PilotState)
    g.add_node("extract_filters", extract_filters)
    g.add_node("retrieve", retrieve)
    g.add_node("summarize", summarize)
    g.add_edge(START, "extract_filters")
    g.add_edge("extract_filters", "retrieve")
    g.add_edge("retrieve", "summarize")
    g.add_edge("summarize", END)
    return g.compile()


pilot_graph = build_graph()


def run_query(query: str) -> dict[str, Any]:
    result = pilot_graph.invoke({"query": query})
    return {
        "filters": result.get("filters", {}),
        "candidate_ids": [c["id"] for c in result.get("matches", [])],
        "candidates": result.get("matches", []),
        "summary": result["summary"],
    }
