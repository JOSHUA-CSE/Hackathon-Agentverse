"""
Pydantic data models for Registration Automation Agent backend.
Defines strict schemas for requests, responses, internal validations, and autofill generation.
"""

from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field


class ProfileInput(BaseModel):
    """User profile details."""
    name: Optional[str] = Field(default="", description="Full name of the user")
    email: Optional[str] = Field(default="", description="Email address")
    phone: Optional[str] = Field(default="", description="Phone number")
    college: Optional[str] = Field(default="", description="College / University name")
    department: Optional[str] = Field(default="", description="Department / Major")
    year: Optional[str] = Field(default="", description="Academic year (e.g. 1st Year, Senior)")
    github: Optional[str] = Field(default="", description="GitHub profile URL")
    linkedin: Optional[str] = Field(default="", description="LinkedIn profile URL")


class TeamInput(BaseModel):
    """Team details."""
    team_name: Optional[str] = Field(default="", description="Name of the team")
    leader: Optional[str] = Field(default="", description="Team leader name or ID")
    members: Optional[List[str]] = Field(default_factory=list, description="List of team member names or IDs")
    team_size: Optional[int] = Field(default=0, description="Declared size of the team")


class DocumentsInput(BaseModel):
    """Uploaded documents status and abstract."""
    resume_uploaded: bool = Field(default=False, description="Whether resume document is uploaded")
    college_id_uploaded: bool = Field(default=False, description="Whether college ID is uploaded")
    project_abstract: Optional[str] = Field(default="", description="Short project abstract or idea summary")


class ProcessInput(BaseModel):
    """Root input containing profile, team, and documents."""
    profile: ProfileInput = Field(default_factory=ProfileInput)
    team: TeamInput = Field(default_factory=TeamInput)
    documents: DocumentsInput = Field(default_factory=DocumentsInput)


class ProcessRequest(BaseModel):
    """POST /process request schema."""
    user_id: str = Field(..., description="Unique user identifier")
    input: ProcessInput = Field(default_factory=ProcessInput)


class ChecklistItem(BaseModel):
    """Individual checklist item state."""
    item: str = Field(..., description="Checklist item name (e.g. Resume)")
    status: str = Field(..., description="Symbolic status, e.g., '✔' or '✘'")
    is_valid: bool = Field(..., description="Boolean validity state")


class AbstractReview(BaseModel):
    """LLM evaluation output for project abstract."""
    summary: str = Field(default="", description="Brief summary of the abstract review")
    strengths: List[str] = Field(default_factory=list, description="Strengths of the abstract")
    weaknesses: List[str] = Field(default_factory=list, description="Weaknesses or missing parts")
    recommendations: List[str] = Field(default_factory=list, description="Actionable improvement suggestions")
    evaluated_by_llm: bool = Field(default=False, description="Flag indicating if LLM evaluated this abstract")
    error: Optional[str] = Field(default=None, description="Error message if LLM execution failed")


class AutofillData(BaseModel):
    """Reusable registration data for autofill capabilities."""
    name: str = ""
    email: str = ""
    phone: str = ""
    college: str = ""
    department: str = ""
    year: str = ""
    github: str = ""
    linkedin: str = ""


class ValidationDetail(BaseModel):
    """Detailed result for each validation step."""
    is_valid: bool
    errors: List[str] = Field(default_factory=list)


class ProcessResultData(BaseModel):
    """Complete processed output data payload."""
    user_id: str
    registration_status: str  # "Not Started", "Incomplete", "Registration Ready"
    completion_percentage: float  # e.g., 87.5
    completion_percentage_formatted: str  # e.g., "88%"
    is_registration_ready: bool
    validation_details: Dict[str, ValidationDetail]
    checklist: List[ChecklistItem]
    autofill_data: AutofillData
    project_abstract_review: AbstractReview
    llm_execution_time_seconds: float = 0.0


class StandardResponse(BaseModel):
    """Standardized API response wrapper according to spec."""
    agent: str = Field(default="Registration Agent", description="Agent identification name")
    status: str = Field(..., description="Status of the response ('success' or 'error')")
    message: str = Field(..., description="Human-readable response message")
    data: Dict[str, Any] = Field(default_factory=dict, description="Response payload")
