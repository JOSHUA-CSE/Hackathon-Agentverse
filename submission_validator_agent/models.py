from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class PPTInput(BaseModel):
    """Pydantic model representing PPT file metadata."""

    filename: Optional[str] = Field(None, description="Filename of presentation slide deck")
    size_mb: Optional[float] = Field(None, description="Size of presentation file in megabytes")


class VideoInput(BaseModel):
    """Pydantic model representing demo video metadata."""

    filename: Optional[str] = Field(None, description="Filename of video recording")
    duration_minutes: Optional[float] = Field(None, description="Duration of presentation video in minutes")
    size_mb: Optional[float] = Field(None, description="Size of video file in megabytes")


class GitHubInput(BaseModel):
    """Pydantic model representing GitHub repository metadata."""

    repository_url: Optional[str] = Field(None, description="URL to the GitHub repository")
    public: Optional[bool] = Field(None, description="Visibility status of the repository")
    readme_present: Optional[bool] = Field(None, description="Whether README.md is present in repository")
    readme_content: Optional[str] = Field(None, description="Optional raw text content of README.md for AI analysis")


class SubmissionInput(BaseModel):
    """Pydantic model for submission validation input details."""

    ppt: Optional[PPTInput] = Field(None, description="PPT metadata")
    video: Optional[VideoInput] = Field(None, description="Video metadata")
    github: Optional[GitHubInput] = Field(None, description="GitHub repository metadata")
    documentation: Optional[bool] = Field(False, description="Documentation uploaded flag")
    abstract: Optional[bool] = Field(False, description="Project abstract uploaded flag")
    screenshots: Optional[bool] = Field(False, description="Project screenshots uploaded flag")
    team_details: Optional[bool] = Field(False, description="Team details uploaded flag")
    demo_link: Optional[str] = Field(None, description="Demo video or live web link")
    operation: Optional[str] = Field("validate_all", description="Specific validation operation to execute or validate_all")


class ProcessRequest(BaseModel):
    """Main input payload for POST /process endpoint."""

    user_id: str = Field(..., description="Unique ID of user requesting validation")
    input: SubmissionInput = Field(..., description="Submission payload to validate")


class CheckItemResult(BaseModel):
    """Result status for individual validation checklist item."""

    item: str
    status: str  # "PASS" or "FAIL"
    symbol: str  # "✔" or "❌"
    details: str


class StandardResponse(BaseModel):
    """Mandatory response envelope for Submission Validator Agent API."""

    agent: str = "Submission Validator Agent"
    status: str = Field(..., description="'success' or 'error'")
    message: str = Field(..., description="Human-readable response message")
    data: Dict[str, Any] = Field(default_factory=dict, description="Response payload data")
