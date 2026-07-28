from pydantic import BaseModel, Field, field_validator
from typing import List, Literal, Optional

class UserProfile(BaseModel):
    name: str = Field(..., min_length=1, description="User's name")
    college: str = Field(..., min_length=1, description="User's college/university")
    year: int = Field(..., ge=1, le=5, description="Student year (must be between 1 and 5)")
    country: str = Field(..., min_length=1, description="User's country")
    skills: List[str] = Field(..., description="List of user's skills")
    interests: List[str] = Field(..., description="List of user's interests/domains")
    preferred_mode: Literal["Online", "Offline"] = Field(..., description="Preferred mode of participation")

    @field_validator("skills")
    @classmethod
    def validate_skills_not_empty(cls, v: List[str]) -> List[str]:
        cleaned = [s.strip() for s in v if s.strip()]
        if not cleaned:
            raise ValueError("skills must not be empty")
        return cleaned

    @field_validator("interests")
    @classmethod
    def validate_interests_not_empty(cls, v: List[str]) -> List[str]:
        cleaned = [i.strip() for i in v if i.strip()]
        if not cleaned:
            raise ValueError("interests must not be empty")
        return cleaned

class Recommendation(BaseModel):
    name: str = Field(..., alias="name")
    theme: str
    description: str
    team_size: str
    registration_deadline: str
    mode: str
    prize: Optional[str] = None
    registration_link: str
    eligible: bool
    reasons: List[str]

    class Config:
        populate_by_name = True

class ProcessResponseData(BaseModel):
    eligible: bool
    recommendations: List[Recommendation]

class ProcessResponse(BaseModel):
    agent: str = "Hackathon Finder & Eligibility Agent"
    status: str = "success"
    message: str = "Hackathons Found"
    data: ProcessResponseData
