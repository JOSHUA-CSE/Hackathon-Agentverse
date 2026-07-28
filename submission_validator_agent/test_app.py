import pytest
from fastapi.testclient import TestClient
from app import app

client = TestClient(app)


def test_health_check():
    """Test GET /health returns standard success format and health metrics."""
    response = client.get("/health")
    assert response.status_code == 200
    json_resp = response.json()
    assert json_resp["agent"] == "Submission Validator Agent"
    assert json_resp["status"] == "success"
    assert "data" in json_resp
    assert json_resp["data"]["status"] == "healthy"


def test_process_valid_submission():
    """Test POST /process with a valid, complete submission payload."""
    payload = {
        "user_id": "user_123",
        "input": {
            "ppt": {
                "filename": "AI_Hackathon_PPT.pdf",
                "size_mb": 9.5
            },
            "video": {
                "filename": "demo_video.mp4",
                "duration_minutes": 4.8,
                "size_mb": 95
            },
            "github": {
                "repository_url": "https://github.com/team/project",
                "public": True,
                "readme_present": True
            },
            "documentation": True,
            "abstract": True,
            "screenshots": True,
            "team_details": True,
            "demo_link": "https://youtu.be/example"
        }
    }
    response = client.post("/process", json=payload)
    assert response.status_code == 200
    json_resp = response.json()
    assert json_resp["agent"] == "Submission Validator Agent"
    assert json_resp["status"] == "success"
    assert json_resp["message"] == "Submission validation completed"
    data = json_resp["data"]
    assert "completion_percentage" in data
    assert "submission_status" in data
    assert data["submission_status"]["PPT"] == "✔"
    assert data["submission_status"]["Video"] == "✔"
    assert data["submission_status"]["README"] == "✔"


def test_process_missing_readme():
    """Test POST /process returns error status envelope when README is missing."""
    payload = {
        "user_id": "user_456",
        "input": {
            "ppt": {"filename": "presentation.pdf", "size_mb": 5.0},
            "video": {"filename": "video.mp4", "duration_minutes": 3.0, "size_mb": 50.0},
            "github": {
                "repository_url": "https://github.com/team/project",
                "public": True,
                "readme_present": False
            },
            "documentation": True,
            "abstract": True,
            "screenshots": True,
            "team_details": True,
            "demo_link": "https://youtu.be/demo"
        }
    }
    response = client.post("/process", json=payload)
    assert response.status_code == 200
    json_resp = response.json()
    assert json_resp["agent"] == "Submission Validator Agent"
    assert json_resp["status"] == "error"
    assert json_resp["message"] == "README file is missing"


def test_process_exceeded_video_duration():
    """Test POST /process detects video duration exceeding max allowed duration (5 mins)."""
    payload = {
        "user_id": "user_789",
        "input": {
            "ppt": {"filename": "slides.pdf", "size_mb": 10.0},
            "video": {"filename": "long_video.mp4", "duration_minutes": 10.5, "size_mb": 80.0},
            "github": {"repository_url": "https://github.com/team/project", "public": True, "readme_present": True},
            "documentation": True,
            "abstract": True,
            "screenshots": True,
            "team_details": True,
            "demo_link": "https://youtu.be/demo"
        }
    }
    response = client.post("/process", json=payload)
    assert response.status_code == 200
    json_resp = response.json()
    assert json_resp["agent"] == "Submission Validator Agent"
    assert json_resp["status"] == "success"
    data = json_resp["data"]
    assert data["submission_status"]["Presentation"] == "❌ Duration Exceeded"


def test_validation_error_handler():
    """Test invalid JSON request payload triggers 422 with standard response structure."""
    response = client.post("/process", json={"invalid": "payload"})
    assert response.status_code == 422
    json_resp = response.json()
    assert json_resp["agent"] == "Submission Validator Agent"
    assert json_resp["status"] == "error"
    assert "Validation Error" in json_resp["message"]
