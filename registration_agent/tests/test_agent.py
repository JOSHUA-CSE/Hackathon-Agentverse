"""
Pytest test suite for Registration Automation Agent backend.
Tests endpoints, validation helpers, edge cases, and response format compliance.
"""

import sys
from pathlib import Path
import pytest
from fastapi.testclient import TestClient

# Ensure registration_agent directory is on sys.path for direct module imports
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app import app
from utils import validate_email_format, validate_phone_number
from service import validate_team

client = TestClient(app)


def test_health_check_endpoint():
    """Test GET /health returns standard 200 response."""
    response = client.get("/health")
    assert response.status_code == 200

    data = response.json()
    assert data["agent"] == "Registration Agent"
    assert data["status"] == "success"
    assert data["message"] == "Agent is healthy"
    assert data["data"] == {}


def test_email_validation_utility():
    """Test email regex validation logic."""
    is_valid, err = validate_email_format("student@university.edu")
    assert is_valid is True
    assert err == ""

    is_valid_invalid, err_invalid = validate_email_format("invalid-email-at-domain.com")
    assert is_valid_invalid is False
    assert "Invalid email format" in err_invalid


def test_phone_validation_utility():
    """Test phone number validation logic."""
    is_valid, err = validate_phone_number("+19876543210")
    assert is_valid is True

    is_valid_letters, err_letters = validate_phone_number("12345ABCDE")
    assert is_valid_letters is False

    is_valid_short, err_short = validate_phone_number("12345")
    assert is_valid_short is False
    assert "10-15 digits" in err_short


def test_team_validation_logic():
    """Test team size bounds logic."""
    from models import TeamInput

    # Valid team
    valid_team = TeamInput(team_name="CyberBots", leader="Alice", members=["Bob", "Charlie"], team_size=3)
    res = validate_team(valid_team)
    assert res["is_valid"] is True

    # Invalid team size (too large)
    large_team = TeamInput(team_name="MegaTeam", leader="Alice", members=["M1", "M2", "M3", "M4", "M5", "M6"], team_size=7)
    res_large = validate_team(large_team)
    assert res_large["is_valid"] is False
    assert any("Maximum team size" in e for e in res_large["errors"])


def test_process_registration_fully_ready():
    """Test POST /process with complete valid input yielding Registration Ready."""
    payload = {
        "user_id": "usr_999",
        "input": {
            "profile": {
                "name": "Jane Doe",
                "email": "jane.doe@tech.edu",
                "phone": "+19876543210",
                "college": "MIT",
                "department": "Computer Science",
                "year": "Senior",
                "github": "https://github.com/janedoe",
                "linkedin": "https://linkedin.com/in/janedoe"
            },
            "team": {
                "team_name": "AlgoRhythms",
                "leader": "Jane Doe",
                "members": ["John Smith", "Alice Wonder"],
                "team_size": 3
            },
            "documents": {
                "resume_uploaded": True,
                "college_id_uploaded": True,
                "project_abstract": "Developing an autonomous multi-agent microservice platform for streamlined hackathon registration."
            }
        }
    }

    response = client.post("/process", json=payload)
    assert response.status_code == 200

    data = response.json()
    assert data["agent"] == "Registration Agent"
    assert data["status"] == "success"
    assert "data" in data

    res_data = data["data"]
    assert res_data["user_id"] == "usr_999"
    assert res_data["registration_status"] == "Registration Ready"
    assert res_data["completion_percentage"] == 100.0
    assert res_data["is_registration_ready"] is True
    assert res_data["autofill_data"]["name"] == "Jane Doe"
    assert len(res_data["checklist"]) == 7
    assert all(item["is_valid"] for item in res_data["checklist"])


def test_process_registration_incomplete():
    """Test POST /process with missing document and invalid email yielding Incomplete status."""
    payload = {
        "user_id": "usr_888",
        "input": {
            "profile": {
                "name": "John Smith",
                "email": "bademailformat",
                "phone": "123",  # Invalid phone
                "college": "State Univ",
                "department": "IT",
                "year": "2nd Year",
                "github": "",
                "linkedin": ""
            },
            "team": {
                "team_name": "CodeBreakers",
                "leader": "John Smith",
                "members": [],
                "team_size": 1
            },
            "documents": {
                "resume_uploaded": False,  # Missing resume
                "college_id_uploaded": True,
                "project_abstract": ""  # Missing abstract
            }
        }
    }

    response = client.post("/process", json=payload)
    assert response.status_code == 200

    data = response.json()
    assert data["status"] == "success"

    res_data = data["data"]
    assert res_data["registration_status"] == "Incomplete"
    assert res_data["completion_percentage"] < 100.0
    assert res_data["is_registration_ready"] is False

    # Verify checklist has invalid flags
    checklist_dict = {item["item"]: item["is_valid"] for item in res_data["checklist"]}
    assert checklist_dict["Resume"] is False
    assert checklist_dict["Email"] is False
    assert checklist_dict["Phone"] is False
    assert checklist_dict["Project Abstract"] is False


def test_invalid_payload_error_format():
    """Test POST /process with invalid schema returns standard 400 error format."""
    bad_payload = {
        "invalid_key": "missing user_id and input"
    }

    response = client.post("/process", json=bad_payload)
    assert response.status_code == 400

    data = response.json()
    assert data["agent"] == "Registration Agent"
    assert data["status"] == "error"
    assert "Invalid payload format" in data["message"]
