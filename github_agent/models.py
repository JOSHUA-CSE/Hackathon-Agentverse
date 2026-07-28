"""
Pydantic data models for GitHub Manager Agent backend.
Defines strict schemas for requests, responses, repository structure, issues, milestones, and progress tracking.
"""

from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field


class ProcessInput(BaseModel):
    """Input payload for GitHub project organization."""
    repository_name: str = Field(..., description="Name of the GitHub repository")
    description: str = Field(..., description="Short description of the repository")
    visibility: str = Field(default="private", description="Repository visibility ('public' or 'private')")
    team_members: List[str] = Field(default_factory=list, description="List of team member names or usernames")
    project_type: Optional[str] = Field(default="FastAPI", description="Technology stack / project framework type")
    features: Optional[List[str]] = Field(default_factory=list, description="List of core feature requirements")


class ProcessRequest(BaseModel):
    """POST /process request body wrapper."""
    user_id: str = Field(..., description="Unique identifier of the user")
    input: ProcessInput = Field(..., description="GitHub project information")


class RepositoryInfo(BaseModel):
    """Repository metadata summary."""
    name: str
    visibility: str
    description: Optional[str] = ""


class Milestone(BaseModel):
    """GitHub Milestone representation."""
    title: str = Field(..., description="Title of the milestone")
    description: str = Field(..., description="Detailed description of the milestone goals")
    due_date: Optional[str] = Field(default=None, description="Target completion phase or date")
    state: str = Field(default="open", description="Milestone state ('open' or 'closed')")


class Issue(BaseModel):
    """GitHub Issue representation."""
    title: str = Field(..., description="Issue title")
    description: str = Field(default="", description="Detailed issue description and task checklist")
    assignee: str = Field(..., description="Assigned team member")
    priority: str = Field(default="Medium", description="Priority level ('High', 'Medium', 'Low')")
    labels: List[str] = Field(default_factory=list, description="Issue labels (e.g. ['feature', 'backend'])")
    state: str = Field(default="open", description="Issue state ('open' or 'closed')")


class ProgressTracker(BaseModel):
    """Repository progress and completion metrics."""
    total_issues: int = Field(default=0, description="Total number of created issues")
    completed_issues: int = Field(default=0, description="Number of completed issues")
    milestones: int = Field(default=0, description="Total milestone count")
    completion: float = Field(default=0.0, description="Percentage of completion (0 - 100)")


class ProjectDocumentation(BaseModel):
    """Project architecture and workflow documentation payload."""
    architecture: str = Field(..., description="System architecture and module organization summary")
    development_workflow: str = Field(..., description="Git branching and issue management workflow rules")


class ProcessResultData(BaseModel):
    """Complete output payload matching standard response requirements."""
    repository: RepositoryInfo
    project_structure: List[str]
    readme: str
    milestones: List[Milestone]
    issues: List[Issue]
    branches: List[str]
    progress: ProgressTracker
    documentation: ProjectDocumentation
    llm_execution_time_seconds: float = 0.0


class StandardResponse(BaseModel):
    """Standardized API response schema for GitHub Manager Agent."""
    agent: str = Field(default="GitHub Manager Agent", description="Agent identity string")
    status: str = Field(..., description="Response status ('success' or 'error')")
    message: str = Field(..., description="Human-readable response message")
    data: Dict[str, Any] = Field(default_factory=dict, description="Response payload data")
