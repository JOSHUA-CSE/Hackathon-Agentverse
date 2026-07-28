from datetime import datetime, date, timedelta
from typing import Any, Dict, List, Optional
from config import settings


def build_success_response(message: str, data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Construct standard success response adhering to required format."""
    return {
        "agent": settings.AGENT_NAME,
        "status": "success",
        "message": message,
        "data": data if data is not None else {}
    }


def build_error_response(message: str, data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Construct standard error response adhering to required format."""
    return {
        "agent": settings.AGENT_NAME,
        "status": "error",
        "message": message,
        "data": data if data is not None else {}
    }


def parse_date(date_str: str) -> Optional[date]:
    """Parse date string in YYYY-MM-DD format."""
    try:
        return datetime.strptime(date_str.strip(), "%Y-%m-%d").date()
    except (ValueError, AttributeError):
        return None


def get_today_date() -> date:
    """Return today's date."""
    return date.today()


def is_overdue(deadline_str: str, status: str) -> bool:
    """Check if task/deadline is overdue (deadline passed and status not completed)."""
    if status and status.lower() == "completed":
        return False
    
    d = parse_date(deadline_str)
    if not d:
        return False
    
    return d < get_today_date()


def is_today(deadline_str: str) -> bool:
    """Check if task/deadline date is today."""
    d = parse_date(deadline_str)
    if not d:
        return False
    return d == get_today_date()


def is_within_next_days(deadline_str: str, days: int = 7) -> bool:
    """Check if task deadline falls within today and the next N days."""
    d = parse_date(deadline_str)
    if not d:
        return False
    
    today = get_today_date()
    end_date = today + timedelta(days=days)
    return today <= d <= end_date


def calculate_completion_stats(tasks: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Calculate completion percentage and task statistics."""
    total_tasks = len(tasks)
    if total_tasks == 0:
        return {
            "total_tasks": 0,
            "completed_tasks": 0,
            "pending_tasks": 0,
            "in_progress_tasks": 0,
            "completion_percentage": 0.0
        }
    
    completed_count = sum(1 for t in tasks if t.get("status", "").lower() == "completed")
    pending_count = sum(1 for t in tasks if t.get("status", "").lower() == "pending")
    in_progress_count = sum(1 for t in tasks if t.get("status", "").lower() == "in progress")
    
    percentage = round((completed_count / total_tasks) * 100, 2)
    
    return {
        "total_tasks": total_tasks,
        "completed_tasks": completed_count,
        "pending_tasks": pending_count,
        "in_progress_tasks": in_progress_count,
        "completion_percentage": percentage
    }
