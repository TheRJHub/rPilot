"""rPilot API: conversational candidate search for the Recruitment Flow dashboard."""

from fastapi import FastAPI
from pydantic import BaseModel, Field

from app.graph import run_query

app = FastAPI(title="rPilot", version="0.1.0", description="LangGraph-powered recruiter assistant (work in progress)")


class QueryRequest(BaseModel):
    query: str = Field(..., min_length=1, examples=["Show me all Python devs who cleared L1 screening"])


class QueryResponse(BaseModel):
    filters: dict
    candidate_ids: list[str]
    candidates: list[dict]
    summary: str


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/query", response_model=QueryResponse)
def query(req: QueryRequest) -> QueryResponse:
    """Turn a free-form recruiter question into filters, matching candidates and a short summary."""
    return QueryResponse(**run_query(req.query))
