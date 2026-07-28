import uuid
import logging
from datetime import datetime, date
from typing import Any, Dict, List, Optional
import asyncio

from config import settings
from models import Task, Deadline, TaskStatus, TaskPriority, ProcessInputPayload
from utils import (
    build_success_response,
    build_error_response,
    parse_date,
    get_today_date,
    is_overdue,
    is_today,
    is_within_next_days,
    calculate_completion_stats
)
from prompts import SYSTEM_PROMPT, LLM_TASK_PARSER_PROMPT

logger = logging.getLogger("deadline_agent")

# Try importing LangChain ChatOllama
try:
    from langchain_ollama import ChatOllama
    from langchain_core.prompts import PromptTemplate
    LANGCHAIN_OLLAMA_AVAILABLE = True
except ImportError:
    LANGCHAIN_OLLAMA_AVAILABLE = False
    logger.warning("langchain-ollama module not installed or unavailable. LLM features will run in fallback mode.")


class TaskManagementService:
    """Service layer managing project deadlines, tasks, progress metrics, and LangChain Ollama integration."""

    def __init__(self) -> None:
        self._tasks: Dict[str, Dict[str, Any]] = {}
        self._deadlines: Dict[str, Dict[str, Any]] = {}
        self._lock = asyncio.Lock()
        self._init_default_data()

    def _init_default_data(self) -> None:
        """Seed default milestones and standard project deadlines."""
        default_deadlines = [
            {"name": "Registration deadline", "due_date": "2026-08-01", "category": "Milestone"},
            {"name": "PPT deadline", "due_date": "2026-08-10", "category": "Presentation"},
            {"name": "Demo deadline", "due_date": "2026-08-15", "category": "Development"},
            {"name": "Video deadline", "due_date": "2026-08-18", "category": "Media"},
            {"name": "Final submission", "due_date": "2026-08-25", "category": "Submission"},
            {"name": "Presentation date", "due_date": "2026-08-28", "category": "Event"},
        ]
        for d in default_deadlines:
            deadline_id = str(uuid.uuid4())[:8]
            self._deadlines[deadline_id] = {
                "id": deadline_id,
                "name": d["name"],
                "due_date": d["due_date"],
                "category": d["category"],
                "description": f"Standard milestone: {d['name']}"
            }

    async def add_project_deadline(self, deadline_data: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """Add a new project deadline/milestone."""
        if not deadline_data or not isinstance(deadline_data, dict):
            return build_error_response("Deadline details are missing")

        name = deadline_data.get("name")
        due_date = deadline_data.get("due_date") or deadline_data.get("deadline")

        if not name:
            return build_error_response("Deadline name is missing")
        if not due_date:
            return build_error_response("Deadline date is missing")

        parsed_d = parse_date(str(due_date))
        if not parsed_d:
            return build_error_response("Invalid date format. Expected YYYY-MM-DD")

        deadline_id = str(uuid.uuid4())[:8]
        new_deadline = {
            "id": deadline_id,
            "name": name,
            "due_date": str(due_date),
            "category": deadline_data.get("category", "General"),
            "description": deadline_data.get("description", "")
        }

        async with self._lock:
            self._deadlines[deadline_id] = new_deadline

        logger.info(f"Added project deadline: {name} ({due_date})")
        return build_success_response("Project deadline added successfully", {"deadline": new_deadline})

    async def assign_task(self, task_data: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """Assign/create a new task."""
        if not task_data or not isinstance(task_data, dict):
            return build_error_response("Task details are missing")

        title = task_data.get("title")
        assigned_to = task_data.get("assigned_to")
        deadline = task_data.get("deadline")
        priority = task_data.get("priority", "Medium")

        if not title:
            return build_error_response("Task title is missing")
        if not assigned_to:
            return build_error_response("Task assignee (assigned_to) is missing")
        if not deadline:
            return build_error_response("Task deadline is missing")

        parsed_d = parse_date(str(deadline))
        if not parsed_d:
            return build_error_response("Invalid task deadline format. Expected YYYY-MM-DD")

        task_id = str(uuid.uuid4())[:8]
        now_str = datetime.now().isoformat()
        
        new_task = {
            "id": task_id,
            "title": title,
            "description": task_data.get("description", ""),
            "assigned_to": assigned_to,
            "deadline": str(deadline),
            "priority": priority,
            "status": task_data.get("status", "Pending"),
            "created_at": now_str,
            "updated_at": now_str
        }

        async with self._lock:
            self._tasks[task_id] = new_task

        logger.info(f"Assigned task '{title}' to {assigned_to} with deadline {deadline}")
        return build_success_response("Task assigned successfully", {"task": new_task})

    async def update_task_status(self, payload: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """Update task status (Pending, In Progress, Completed)."""
        if not payload or not isinstance(payload, dict):
            return build_error_response("Update payload is missing")

        task_id = payload.get("task_id")
        new_status = payload.get("status")
        title = payload.get("title")

        if not new_status:
            return build_error_response("New task status is missing")

        valid_statuses = ["pending", "in progress", "completed"]
        if str(new_status).lower() not in valid_statuses:
            return build_error_response(f"Invalid status '{new_status}'. Allowed values: Pending, In Progress, Completed")

        # Format status nicely
        formatted_status = "In Progress" if new_status.lower() == "in progress" else new_status.capitalize()

        async with self._lock:
            target_task_id = None
            if task_id and task_id in self._tasks:
                target_task_id = task_id
            elif title:
                for tid, t in self._tasks.items():
                    if t["title"].lower() == str(title).lower():
                        target_task_id = tid
                        break
            
            if not target_task_id:
                # If searching by task_id in task dict
                if not task_id and not title:
                    return build_error_response("Task ID or title is required to update task status")
                return build_error_response("Task not found")

            self._tasks[target_task_id]["status"] = formatted_status
            self._tasks[target_task_id]["updated_at"] = datetime.now().isoformat()
            updated_task = self._tasks[target_task_id]

        logger.info(f"Updated task {target_task_id} status to {formatted_status}")
        return build_success_response("Task status updated successfully", {"task": updated_task})

    async def delete_task(self, payload: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """Delete a task by ID or title."""
        if not payload or not isinstance(payload, dict):
            return build_error_response("Delete payload is missing")

        task_id = payload.get("task_id")
        title = payload.get("title")

        if not task_id and not title:
            return build_error_response("Task ID or title is required to delete task")

        async with self._lock:
            target_id = None
            if task_id and task_id in self._tasks:
                target_id = task_id
            elif title:
                for tid, t in self._tasks.items():
                    if t["title"].lower() == str(title).lower():
                        target_id = tid
                        break

            if not target_id:
                return build_error_response("Task not found")

            deleted_task = self._tasks.pop(target_id)

        logger.info(f"Deleted task {target_id} ('{deleted_task.get('title')}')")
        return build_success_response("Task deleted successfully", {"deleted_task": deleted_task})

    async def view_all_tasks(self) -> Dict[str, Any]:
        """Retrieve all registered tasks."""
        async with self._lock:
            task_list = list(self._tasks.values())
        return build_success_response("Retrieved all tasks successfully", {"tasks": task_list, "total_count": len(task_list)})

    async def generate_today_tasks(self) -> Dict[str, Any]:
        """Generate today's task list (tasks due today)."""
        async with self._lock:
            today_tasks = [t for t in self._tasks.values() if is_today(t.get("deadline", ""))]
        return build_success_response("Today's tasks generated successfully", {"today_tasks": today_tasks, "count": len(today_tasks)})

    async def generate_weekly_tasks(self) -> Dict[str, Any]:
        """Generate weekly task list (tasks due in the next 7 days)."""
        async with self._lock:
            weekly_tasks = [t for t in self._tasks.values() if is_within_next_days(t.get("deadline", ""), days=7)]
        # Sort by deadline
        weekly_tasks.sort(key=lambda x: parse_date(x.get("deadline", "")) or date.max)
        return build_success_response("Weekly task list generated successfully", {"weekly_tasks": weekly_tasks, "count": len(weekly_tasks)})

    async def view_upcoming_deadlines(self) -> Dict[str, Any]:
        """Return all upcoming project deadlines sorted by nearest date."""
        today = get_today_date()
        async with self._lock:
            upcoming = []
            for d in self._deadlines.values():
                p_date = parse_date(d.get("due_date", ""))
                if p_date and p_date >= today:
                    upcoming.append(d)

        # Sort by due_date ascending
        upcoming.sort(key=lambda x: parse_date(x.get("due_date", "")) or date.max)
        return build_success_response("Upcoming deadlines fetched successfully", {"upcoming_deadlines": upcoming, "count": len(upcoming)})

    async def calculate_completion_percentage(self) -> Dict[str, Any]:
        """Calculate and return task completion statistics."""
        async with self._lock:
            task_list = list(self._tasks.values())

        stats = calculate_completion_stats(task_list)
        return build_success_response("Completion percentage calculated successfully", stats)

    async def view_overdue_tasks(self) -> Dict[str, Any]:
        """Return tasks whose deadline has passed and are not completed."""
        async with self._lock:
            overdue = [t for t in self._tasks.values() if is_overdue(t.get("deadline", ""), t.get("status", ""))]

        # Also sort by deadline ascending
        overdue.sort(key=lambda x: parse_date(x.get("deadline", "")) or date.min)
        return build_success_response("Overdue tasks retrieved successfully", {"overdue_tasks": overdue, "count": len(overdue)})

    async def process_llm_query(self, query: str) -> Dict[str, Any]:
        """Process natural language queries using LangChain and ChatOllama."""
        if not LANGCHAIN_OLLAMA_AVAILABLE:
            return build_error_response("LangChain Ollama integration is not available in environment.")

        try:
            llm = ChatOllama(
                base_url=settings.OLLAMA_BASE_URL,
                model=settings.OLLAMA_MODEL,
                temperature=0.2
            )
            async with self._lock:
                tasks_summary = list(self._tasks.values())
                deadlines_summary = list(self._deadlines.values())

            prompt = PromptTemplate(
                template=LLM_TASK_PARSER_PROMPT,
                input_variables=["user_input", "current_date", "known_tasks", "known_deadlines"]
            )

            chain = prompt | llm
            response = await chain.ainvoke({
                "user_input": query,
                "current_date": str(get_today_date()),
                "known_tasks": tasks_summary,
                "known_deadlines": deadlines_summary
            })

            return build_success_response("LLM response generated successfully", {"answer": response.content})
        except Exception as e:
            logger.error(f"Error invoking Ollama model: {str(e)}")
            return build_error_response(f"Ollama connection error: {str(e)}")

    async def process_operation(self, operation: str, payload: ProcessInputPayload) -> Dict[str, Any]:
        """Route input operation to appropriate service method."""
        op = operation.lower().strip()

        # 1. Add project deadlines
        if op in ["add_deadline", "add_project_deadline", "add_project_deadlines"]:
            data = payload.deadline or payload.task
            return await self.add_project_deadline(data)

        # 2. Assign tasks
        elif op in ["assign_task", "create_task"]:
            return await self.assign_task(payload.task)

        # 3. Update task status
        elif op in ["update_task_status", "update_task"]:
            update_data = {
                "task_id": payload.task_id or (payload.task.get("id") if payload.task else None),
                "status": payload.status or (payload.task.get("status") if payload.task else None),
                "title": payload.task.get("title") if payload.task else None
            }
            return await self.update_task_status(update_data)

        # 4. Delete task
        elif op in ["delete_task", "remove_task"]:
            delete_data = {
                "task_id": payload.task_id or (payload.task.get("id") if payload.task else None),
                "title": payload.task.get("title") if payload.task else None
            }
            return await self.delete_task(delete_data)

        # 5. View all tasks
        elif op in ["view_all_tasks", "get_all_tasks", "all_tasks"]:
            return await self.view_all_tasks()

        # 6. Generate today's tasks
        elif op in ["generate_today_tasks", "generate_today_task_list", "today_tasks"]:
            return await self.generate_today_tasks()

        # 7. Generate weekly tasks
        elif op in ["generate_weekly_tasks", "generate_weekly_task_list", "weekly_tasks"]:
            return await self.generate_weekly_tasks()

        # 8. View upcoming deadlines
        elif op in ["view_upcoming_deadlines", "upcoming_deadlines"]:
            return await self.view_upcoming_deadlines()

        # 9. Calculate completion percentage
        elif op in ["calculate_completion_percentage", "completion_percentage", "progress"]:
            return await self.calculate_completion_percentage()

        # 10. View overdue tasks
        elif op in ["view_overdue_tasks", "overdue_tasks"]:
            return await self.view_overdue_tasks()

        # 11. LLM query
        elif op in ["llm_query", "ask_assistant", "query"]:
            query_str = payload.query or "Summarize current tasks and deadlines"
            return await self.process_llm_query(query_str)

        else:
            return build_error_response(f"Unsupported operation: '{operation}'")
