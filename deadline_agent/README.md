# Deadline & Task Management Agent Backend

An AI-powered microservice backend built with **FastAPI**, **LangChain**, and **Ollama** (`llama3.1:8b`). Designed as part of a Multi-Agent AI System to track project deadlines, manage tasks, assign work to team members, monitor completion metrics, generate daily/weekly task lists, and identify overdue work items.

---

## 🚀 Tech Stack

- **Language:** Python 3.13
- **Framework:** FastAPI
- **LLM Engine:** Ollama (`llama3.1:8b`)
- **LLM Orchestration:** LangChain (`langchain-ollama`)
- **Data Validation:** Pydantic
- **Configuration:** python-dotenv (`.env`)
- **HTTP Client:** httpx
- **Logging:** Python native `logging`
- **Testing:** pytest
- **ASGI Server:** uvicorn

---

## 📂 Project Structure

```text
deadline_agent/
├── app.py              # FastAPI application, route handlers, error & logging middleware
├── service.py          # Core logic, task/deadline manager, LangChain ChatOllama integration
├── prompts.py          # Agent system prompt and LangChain prompt templates
├── models.py           # Pydantic schemas for requests, responses, tasks, and deadlines
├── utils.py            # Date parsers, percentage calculators, standard JSON response constructors
├── config.py           # Settings loader reading environment variables from .env
├── requirements.txt    # Mandatory dependencies
├── .env.example        # Environment variable template
├── .env                # Active configuration file
├── test_app.py         # Pytest suite for end-to-end endpoint and response validation
└── README.md           # Documentation
```

---

## ⚙️ Configuration & Environment Variables

Copy `.env.example` to `.env` and set your configuration options:

```ini
# Ollama Configuration
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.1:8b

# Logging Level
LOG_LEVEL=INFO
```

---

## 📦 Installation & Running

### 1. Prerequisites
- Python 3.13 installed.
- Ollama running locally (optional for core operations, required for LLM query processing):
  ```bash
  ollama serve
  ollama run llama3.1:8b
  ```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Run FastAPI Application
```bash
uvicorn app:app --reload --host 0.0.0.0 --port 8000
```
The server will start at `http://localhost:8000`. Direct your browser to `http://localhost:8000/docs` to open the interactive Swagger API documentation.

### 4. Run Pytest Suite
```bash
pytest test_app.py -v
```

---

## 📡 Mandatory Common Response Format

Every single API response adheres strictly to the mandatory format:

### Success Response Envelope
```json
{
    "agent": "Deadline & Task Management Agent",
    "status": "success",
    "message": "Task assigned successfully",
    "data": { ... }
}
```

### Error Response Envelope
```json
{
    "agent": "Deadline & Task Management Agent",
    "status": "error",
    "message": "Task deadline is missing",
    "data": {}
}
```

---

## 🔌 API Endpoints & Operations

### 1. Health Check
- **Endpoint:** `GET /health`
- **Description:** Checks backend status and Ollama configuration.
- **Sample Response:**
```json
{
    "agent": "Deadline & Task Management Agent",
    "status": "success",
    "message": "Service is healthy and operating normally",
    "data": {
        "service": "Deadline & Task Management Agent",
        "status": "healthy",
        "timestamp": "2026-07-28T10:30:00.000000",
        "ollama_config": {
            "base_url": "http://localhost:11434",
            "model": "llama3.1:8b"
        }
    }
}
```

---

### 2. Main Processing Endpoint
- **Endpoint:** `POST /process`
- **Description:** Main operation entry point supporting task assignment, deadline tracking, progress monitoring, list generation, and LLM assistance.

---

#### 🌟 Supported Operations & Sample Payloads

##### Operation 1: `add_deadline` (Add Project Deadline)
```json
{
    "user_id": "123",
    "input": {
        "operation": "add_deadline",
        "deadline": {
            "name": "Registration deadline",
            "due_date": "2026-08-01",
            "category": "Milestone",
            "description": "Final team registration date"
        }
    }
}
```
**Sample Response:**
```json
{
    "agent": "Deadline & Task Management Agent",
    "status": "success",
    "message": "Project deadline added successfully",
    "data": {
        "deadline": {
            "id": "a1b2c3d4",
            "name": "Registration deadline",
            "due_date": "2026-08-01",
            "category": "Milestone",
            "description": "Final team registration date"
        }
    }
}
```

---

##### Operation 2: `assign_task` (Assign Task)
```json
{
    "user_id": "123",
    "input": {
        "operation": "assign_task",
        "task": {
            "title": "Develop Backend APIs",
            "assigned_to": "Joshua",
            "deadline": "2026-08-20",
            "priority": "High",
            "description": "Build FastAPI backend endpoints"
        }
    }
}
```
**Sample Response:**
```json
{
    "agent": "Deadline & Task Management Agent",
    "status": "success",
    "message": "Task assigned successfully",
    "data": {
        "task": {
            "id": "e5f6g7h8",
            "title": "Develop Backend APIs",
            "description": "Build FastAPI backend endpoints",
            "assigned_to": "Joshua",
            "deadline": "2026-08-20",
            "priority": "High",
            "status": "Pending",
            "created_at": "2026-07-28T10:30:00.000000",
            "updated_at": "2026-07-28T10:30:00.000000"
        }
    }
}
```

---

##### Operation 3: `update_task_status` (Update Task Status)
```json
{
    "user_id": "123",
    "input": {
        "operation": "update_task_status",
        "task_id": "e5f6g7h8",
        "status": "Completed"
    }
}
```
**Sample Response:**
```json
{
    "agent": "Deadline & Task Management Agent",
    "status": "success",
    "message": "Task status updated successfully",
    "data": {
        "task": {
            "id": "e5f6g7h8",
            "title": "Develop Backend APIs",
            "assigned_to": "Joshua",
            "deadline": "2026-08-20",
            "status": "Completed"
        }
    }
}
```

---

##### Operation 4: `generate_today_tasks` (Daily Task List)
```json
{
    "user_id": "123",
    "input": {
        "operation": "generate_today_tasks"
    }
}
```

---

##### Operation 5: `generate_weekly_tasks` (Weekly Task List - Next 7 Days)
```json
{
    "user_id": "123",
    "input": {
        "operation": "generate_weekly_tasks"
    }
}
```

---

##### Operation 6: `view_upcoming_deadlines` (Upcoming Milestones)
```json
{
    "user_id": "123",
    "input": {
        "operation": "view_upcoming_deadlines"
    }
}
```

---

##### Operation 7: `calculate_completion_percentage` (Progress Monitoring)
```json
{
    "user_id": "123",
    "input": {
        "operation": "calculate_completion_percentage"
    }
}
```
**Sample Response:**
```json
{
    "agent": "Deadline & Task Management Agent",
    "status": "success",
    "message": "Completion percentage calculated successfully",
    "data": {
        "total_tasks": 5,
        "completed_tasks": 4,
        "pending_tasks": 1,
        "in_progress_tasks": 0,
        "completion_percentage": 80.0
    }
}
```

---

##### Operation 8: `view_overdue_tasks` (Overdue Tasks)
```json
{
    "user_id": "123",
    "input": {
        "operation": "view_overdue_tasks"
    }
}
```

---

##### Operation 9: `delete_task` (Delete Task)
```json
{
    "user_id": "123",
    "input": {
        "operation": "delete_task",
        "task_id": "e5f6g7h8"
    }
}
```

---

##### Operation 10: `llm_query` (AI Task Assistance via LangChain Ollama)
```json
{
    "user_id": "123",
    "input": {
        "operation": "llm_query",
        "query": "Which tasks are at risk of missing their deadlines?"
    }
}
```

---

## 🧪 Testing

Run tests with pytest:
```bash
pytest test_app.py -v
```
All test cases validate:
1. Endpoint availability and correct HTTP status codes.
2. 100% adherence to the **Mandatory Common Response Format**.
3. Correct logic for overdue calculations, weekly filters, and metrics percentage math.
