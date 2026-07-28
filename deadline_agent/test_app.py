import pytest
from datetime import date, timedelta
from fastapi.testclient import TestClient
from app import app

client = TestClient(app)


def assert_mandatory_response_format(response_json: dict, expected_status: str):
    """Verify that response matches mandatory schema exactly."""
    assert "agent" in response_json
    assert response_json["agent"] == "Deadline & Task Management Agent"
    assert "status" in response_json
    assert response_json["status"] == expected_status
    assert "message" in response_json
    assert isinstance(response_json["message"], str)
    assert "data" in response_json
    assert isinstance(response_json["data"], dict)


def test_health_endpoint():
    """Test GET /health returns 200 OK and standard success structure."""
    response = client.get("/health")
    assert response.status_code == 200
    json_data = response.json()
    assert_mandatory_response_format(json_data, "success")
    assert json_data["data"]["status"] == "healthy"


def test_add_project_deadline():
    """Test adding a project deadline."""
    payload = {
        "user_id": "usr_001",
        "input": {
            "operation": "add_deadline",
            "deadline": {
                "name": "Registration deadline",
                "due_date": "2026-08-05",
                "category": "Registration",
                "description": "Team registration deadline"
            }
        }
    }
    response = client.post("/process", json=payload)
    assert response.status_code == 200
    json_data = response.json()
    assert_mandatory_response_format(json_data, "success")
    assert "deadline" in json_data["data"]
    assert json_data["data"]["deadline"]["name"] == "Registration deadline"


def test_assign_task_success():
    """Test assigning a new task."""
    today = date.today().isoformat()
    payload = {
        "user_id": "123",
        "input": {
            "operation": "assign_task",
            "task": {
                "title": "Develop Backend APIs",
                "assigned_to": "Joshua",
                "deadline": today,
                "priority": "High",
                "description": "Build FastAPI backend endpoints"
            }
        }
    }
    response = client.post("/process", json=payload)
    assert response.status_code == 200
    json_data = response.json()
    assert_mandatory_response_format(json_data, "success")
    assert json_data["message"] == "Task assigned successfully"
    assert json_data["data"]["task"]["title"] == "Develop Backend APIs"
    assert json_data["data"]["task"]["assigned_to"] == "Joshua"


def test_assign_task_missing_deadline():
    """Test assigning a task with missing deadline triggers standard error response."""
    payload = {
        "user_id": "123",
        "input": {
            "operation": "assign_task",
            "task": {
                "title": "Unscheduled Task",
                "assigned_to": "Joshua"
            }
        }
    }
    response = client.post("/process", json=payload)
    assert response.status_code == 200
    json_data = response.json()
    assert_mandatory_response_format(json_data, "error")
    assert json_data["message"] == "Task deadline is missing"


def test_update_task_status():
    """Test updating task status."""
    # First assign a task
    today = date.today().isoformat()
    assign_payload = {
        "user_id": "123",
        "input": {
            "operation": "assign_task",
            "task": {
                "title": "Write Unit Tests",
                "assigned_to": "Sarah",
                "deadline": today,
                "priority": "Medium"
            }
        }
    }
    assign_res = client.post("/process", json=assign_payload).json()
    task_id = assign_res["data"]["task"]["id"]

    # Update status to Completed
    update_payload = {
        "user_id": "123",
        "input": {
            "operation": "update_task_status",
            "task_id": task_id,
            "status": "Completed"
        }
    }
    response = client.post("/process", json=update_payload)
    assert response.status_code == 200
    json_data = response.json()
    assert_mandatory_response_format(json_data, "success")
    assert json_data["data"]["task"]["status"] == "Completed"


def test_generate_today_tasks():
    """Test generating today's tasks."""
    payload = {
        "user_id": "123",
        "input": {
            "operation": "generate_today_tasks"
        }
    }
    response = client.post("/process", json=payload)
    assert response.status_code == 200
    json_data = response.json()
    assert_mandatory_response_format(json_data, "success")
    assert "today_tasks" in json_data["data"]


def test_generate_weekly_tasks():
    """Test generating weekly tasks (next 7 days)."""
    payload = {
        "user_id": "123",
        "input": {
            "operation": "generate_weekly_tasks"
        }
    }
    response = client.post("/process", json=payload)
    assert response.status_code == 200
    json_data = response.json()
    assert_mandatory_response_format(json_data, "success")
    assert "weekly_tasks" in json_data["data"]


def test_view_upcoming_deadlines():
    """Test viewing upcoming project deadlines."""
    payload = {
        "user_id": "123",
        "input": {
            "operation": "view_upcoming_deadlines"
        }
    }
    response = client.post("/process", json=payload)
    assert response.status_code == 200
    json_data = response.json()
    assert_mandatory_response_format(json_data, "success")
    assert "upcoming_deadlines" in json_data["data"]


def test_calculate_completion_percentage():
    """Test completion percentage calculation."""
    payload = {
        "user_id": "123",
        "input": {
            "operation": "calculate_completion_percentage"
        }
    }
    response = client.post("/process", json=payload)
    assert response.status_code == 200
    json_data = response.json()
    assert_mandatory_response_format(json_data, "success")
    assert "completion_percentage" in json_data["data"]
    assert "total_tasks" in json_data["data"]
    assert "completed_tasks" in json_data["data"]


def test_view_overdue_tasks():
    """Test viewing overdue tasks."""
    # Assign an overdue task
    past_date = (date.today() - timedelta(days=5)).isoformat()
    assign_payload = {
        "user_id": "123",
        "input": {
            "operation": "assign_task",
            "task": {
                "title": "Overdue Feature Fix",
                "assigned_to": "Alex",
                "deadline": past_date,
                "priority": "High"
            }
        }
    }
    client.post("/process", json=assign_payload)

    # Fetch overdue tasks
    payload = {
        "user_id": "123",
        "input": {
            "operation": "view_overdue_tasks"
        }
    }
    response = client.post("/process", json=payload)
    assert response.status_code == 200
    json_data = response.json()
    assert_mandatory_response_format(json_data, "success")
    assert "overdue_tasks" in json_data["data"]
    overdue_titles = [t["title"] for t in json_data["data"]["overdue_tasks"]]
    assert "Overdue Feature Fix" in overdue_titles


def test_unsupported_operation():
    """Test invalid operation error response."""
    payload = {
        "user_id": "123",
        "input": {
            "operation": "invalid_op_name"
        }
    }
    response = client.post("/process", json=payload)
    assert response.status_code == 200
    json_data = response.json()
    assert_mandatory_response_format(json_data, "error")
    assert "Unsupported operation" in json_data["message"]
