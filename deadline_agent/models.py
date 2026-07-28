from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class TaskPriority(str, Enum):
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"
    CRITICAL = "Critical"


class TaskStatus(str, Enum):
    PENDING = "Pending"
    IN_PROGRESS = "In Progress"
    COMPLETED = "Completed"


class Task(BaseModel):
    id: Optional[str] = Field(default=None, description="Unique identifier for the task")
    title: str = Field(..., description="Title of the task")
    description: Optional[str] = Field(default="", description="Detailed description")
    assigned_to: str = Field(..., description="Teammate assigned to the task")
    deadline: str = Field(..., description="Deadline in YYYY-MM-DD format")
    priority: TaskPriority = Field(default=TaskPriority.MEDIUM, description="Priority level")
    status: TaskStatus = Field(default=TaskStatus.PENDING, description="Current task status")
    created_at: Optional[str] = Field(default=None, description="ISO timestamp when created")
    updated_at: Optional[str] = Field(default=None, description="ISO timestamp when updated")


class Deadline(BaseModel):
    id: Optional[str] = Field(default=None, description="Unique identifier for the deadline")
    name: str = Field(..., description="Name of the project milestone/deadline")
    due_date: str = Field(..., description="Due date in YYYY-MM-DD format")
    category: Optional[str] = Field(
        default="General",
        description="Category e.g. Registration, PPT, Demo, Video, Final submission, Presentation date"
    )
    description: Optional[str] = Field(default="", description="Deadline description")


class ProcessInputPayload(BaseModel):
    operation: str = Field(..., description="Name of the operation to perform")
    task: Optional[Dict[str, Any]] = Field(default=None, description="Task details object")
    deadline: Optional[Dict[str, Any]] = Field(default=None, description="Deadline details object")
    task_id: Optional[str] = Field(default=None, description="Task ID for targeted operations")
    status: Optional[str] = Field(default=None, description="New status for task update")
    query: Optional[str] = Field(default=None, description="Natural language query for LLM parsing/assistance")


class ProcessRequest(BaseModel):
    user_id: str = Field(..., description="User ID making the request")
    input: ProcessInputPayload = Field(..., description="Payload containing operation and data")


class StandardResponse(BaseModel):
    agent: str = Field(default="Deadline & Task Management Agent", description="Agent identifier")
    status: str = Field(..., description="Status of the response ('success' or 'error')")
    message: str = Field(..., description="Human-readable response message")
    data: Dict[str, Any] = Field(default_factory=dict, description="Payload dictionary")
