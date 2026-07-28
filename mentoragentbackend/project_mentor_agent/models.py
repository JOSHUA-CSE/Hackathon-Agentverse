from pydantic import BaseModel, Field
from typing import List, Dict, Any

class ProcessInput(BaseModel):
    domain: str = Field(..., min_length=1, description="Industry domain of the project (e.g., Healthcare, FinTech)")
    theme: str = Field(..., min_length=1, description="Technical theme/focus (e.g., AI, Web3, IoT)")
    difficulty: str = Field(..., min_length=1, description="Difficulty level (e.g., Beginner, Intermediate, Advanced)")

class ProcessRequest(BaseModel):
    user_id: str = Field(..., min_length=1, description="Unique ID of the user")
    input: ProcessInput = Field(..., description="Project details input parameters")

class ProjectPlanData(BaseModel):
    problem_statement: str = Field(..., description="Background problem statement description")
    project_idea: str = Field(..., description="Proposed project concept")
    tech_stack: Dict[str, str] = Field(default_factory=dict, description="Recommended technology stack components")
    datasets: List[str] = Field(default_factory=list, description="Recommended datasets")
    apis: List[str] = Field(default_factory=list, description="Recommended APIs and services")
    architecture: str = Field(..., description="High-level system architecture outline")
    roadmap: List[str] = Field(default_factory=list, description="Development roadmap stages")
    presentation: List[str] = Field(default_factory=list, description="Presentation flow slides recommendations")
    judge_preparation: List[str] = Field(default_factory=list, description="Key criteria prep questions")
    ai_suggestions: List[str] = Field(default_factory=list, description="AI models integration details")

class ProcessResponse(BaseModel):
    agent: str = "Project Mentor Agent"
    status: str = "success"
    message: str = "Project plan generated successfully"
    data: ProjectPlanData

class HealthResponse(BaseModel):
    agent: str = "Project Mentor Agent"
    status: str = "success"
    message: str = "Service is healthy"
    data: Dict[str, Any] = Field(default_factory=dict)

class ErrorResponse(BaseModel):
    agent: str = "Project Mentor Agent"
    status: str = "error"
    message: str
    data: Dict[str, Any] = Field(default_factory=dict)
