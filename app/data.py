"""In-memory candidate dataset for the localhost prototype (see task1.md, section 7)."""

from typing import TypedDict


class Candidate(TypedDict):
    id: str
    name: str
    role: str
    skills: list[str]
    experience_years: float
    notice_period_days: int
    l1_status: str  # "pending" | "passed" | "failed"
    current_stage: str  # "Sourcing" | "L1_Screening" | "L2_Simulation" | "Interview" | "Offer" | "Rejected"


CANDIDATES: list[Candidate] = [
    {"id": "C001", "name": "Aarav Mehta", "role": "Python Developer", "skills": ["python", "fastapi", "postgresql"],
     "experience_years": 4, "notice_period_days": 30, "l1_status": "passed", "current_stage": "L2_Simulation"},
    {"id": "C002", "name": "Priya Sharma", "role": "Frontend Engineer", "skills": ["react", "typescript", "css"],
     "experience_years": 3, "notice_period_days": 15, "l1_status": "passed", "current_stage": "Interview"},
    {"id": "C003", "name": "Rohan Iyer", "role": "Python Developer", "skills": ["python", "django", "celery"],
     "experience_years": 2, "notice_period_days": 60, "l1_status": "failed", "current_stage": "Rejected"},
    {"id": "C004", "name": "Sneha Kulkarni", "role": "Backend Engineer", "skills": ["node", "express", "mongodb"],
     "experience_years": 5, "notice_period_days": 30, "l1_status": "passed", "current_stage": "Offer"},
    {"id": "C005", "name": "Vikram Singh", "role": "DevOps Engineer", "skills": ["docker", "kubernetes", "aws"],
     "experience_years": 6, "notice_period_days": 90, "l1_status": "pending", "current_stage": "L1_Screening"},
    {"id": "C006", "name": "Ananya Rao", "role": "Python Developer", "skills": ["python", "langgraph", "fastapi"],
     "experience_years": 3, "notice_period_days": 0, "l1_status": "passed", "current_stage": "L2_Simulation"},
    {"id": "C007", "name": "Karan Patel", "role": "Frontend Engineer", "skills": ["react", "javascript", "redux"],
     "experience_years": 1, "notice_period_days": 30, "l1_status": "pending", "current_stage": "Sourcing"},
    {"id": "C008", "name": "Meera Nair", "role": "Full Stack Developer", "skills": ["react", "node", "python"],
     "experience_years": 4, "notice_period_days": 45, "l1_status": "passed", "current_stage": "L2_Simulation"},
]
