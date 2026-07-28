# GitHub Manager Agent Backend

A production-ready, high-performance Python 3.13 microservice built with **FastAPI**, **Pydantic**, and **LangChain** (`ChatOllama` / `llama3.1:8b`).

This agent acts as an independent sub-agent in the Multi-Agent Hackathon Platform architecture. It assists hackathon teams by automating repository folder structure generation, README generation, milestone planning, issue creation & round-robin assignment, branch strategy recommendations, progress tracking, and project architecture documentation.

---

## Key Features

- **Sequential 9-Step Repository Planning Workflow**:
  1. Repository metadata validation (name, description, visibility, team members)
  2. Project directory structure generation (`/src`, `/backend`, `/frontend`, `/docs`, `/assets`, `/tests`, `/scripts`)
  3. Professional Markdown README generation (via Ollama `llama3.1:8b`)
  4. Milestone planning (Planning, Backend, Integration, Testing, Deployment)
  5. Issue generation based on core features & setup requirements
  6. Fair round-robin issue assignment across team members
  7. Git branch naming strategy (`main`, `develop`, `feature/*`, `bugfix/*`, `hotfix/*`)
  8. Project progress metrics calculation
  9. System architecture & Gitflow workflow documentation generation
- **Graceful Fault Tolerance**: Deterministic logic (validation, folder trees, issue assignment, progress tracking) runs in pure Python. If Ollama is offline or timing out, clean fallback templates are served without failing the API response.
- **Strict API Standard**: Enforces unified JSON response wrapper for both success and error responses.

---

## Mandatory Folder Structure

```
github_agent/
│── app.py             # FastAPI REST endpoints & custom exception handlers
│── service.py         # 9-step processing workflow & Ollama integration
│── prompts.py         # System & user prompt templates for LLM README and docs
│── models.py          # Pydantic schemas for requests, responses, issues, milestones
│── utils.py           # Helper utilities (repo validator, branch formatters, logger)
│── config.py          # Environment configuration loader via python-dotenv
│── requirements.txt   # Dependency list
│── .env.example       # Example environment configuration
│── .env               # Active environment configuration
│── README.md          # Project documentation and API guide
└── tests/             # Pytest suite
    ├── __init__.py
    └── test_agent.py
```

---

## Environment Configuration

Copy `.env.example` to `.env` in the root directory:

```bash
cp .env.example .env
```

Default configuration variables:

```env
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.1:8b
GITHUB_TOKEN=your_github_token
GITHUB_API=https://api.github.com
```

---

## Installation & Setup

1. **Prerequisites**: Python 3.13+ installed.

2. **Install Dependencies**:

   ```bash
   pip install -r requirements.txt
   ```

3. **Start Ollama Service (Optional for LLM Synthesis)**:

   ```bash
   ollama serve
   ollama run llama3.1:8b
   ```

4. **Run the API Server**:

   From inside the `github_agent` directory:

   ```bash
   uvicorn app:app --reload --host 0.0.0.0 --port 8000
   ```

---

## Interactive Swagger & OpenAPI Docs

Once the server is running, access documentation:

- **Swagger UI**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **ReDoc**: [http://localhost:8000/redoc](http://localhost:8000/redoc)

---

## API Specifications

### 1. Health Check Endpoint

- **Method**: `GET`
- **Path**: `/health`
- **Response**:

```json
{
  "agent": "GitHub Manager Agent",
  "status": "success",
  "message": "Agent is healthy",
  "data": {}
}
```

---

### 2. Process GitHub Project Endpoint

- **Method**: `POST`
- **Path**: `/process`
- **Request Body**:

```json
{
  "user_id": "123",
  "input": {
    "repository_name": "hackathon-ai-platform",
    "description": "Multi-Agent Hackathon Platform",
    "visibility": "private",
    "team_members": [
      "Alice",
      "Bob",
      "Charlie"
    ],
    "project_type": "FastAPI",
    "features": [
      "Authentication",
      "Registration",
      "GitHub Manager"
    ]
  }
}
```

- **Sample Success Response**:

```json
{
  "agent": "GitHub Manager Agent",
  "status": "success",
  "message": "Repository planning completed successfully",
  "data": {
    "repository": {
      "name": "hackathon-ai-platform",
      "visibility": "private",
      "description": "Multi-Agent Hackathon Platform"
    },
    "project_structure": [
      "/src",
      "/backend",
      "/frontend",
      "/docs",
      "/assets",
      "/tests",
      "/scripts"
    ],
    "readme": "# hackathon-ai-platform\n\nMulti-Agent Hackathon Platform...",
    "milestones": [
      {
        "title": "Planning & Requirements",
        "description": "Project setup, repository configuration, and architecture design.",
        "due_date": "Phase 1",
        "state": "open"
      }
    ],
    "issues": [
      {
        "title": "Configure Project Repository & Environment",
        "description": "Set up folder structure, python virtual environment, and .env configuration.",
        "assignee": "Alice",
        "priority": "High",
        "labels": ["setup", "config"],
        "state": "open"
      },
      {
        "title": "Implement Authentication API Feature",
        "description": "Develop core logic, API endpoints, Pydantic models, and integration tests for Authentication API.",
        "assignee": "Bob",
        "priority": "High",
        "labels": ["feature", "enhancement"],
        "state": "open"
      }
    ],
    "branches": [
      "main",
      "develop",
      "feature/authentication",
      "feature/registration",
      "feature/github-manager",
      "bugfix/login",
      "hotfix/api"
    ],
    "progress": {
      "total_issues": 6,
      "completed_issues": 0,
      "milestones": 5,
      "completion": 0.0
    },
    "documentation": {
      "architecture": "Microservice architecture based on FastAPI...",
      "development_workflow": "Gitflow strategy: main (production), develop (integration)..."
    },
    "llm_execution_time_seconds": 1.234
  }
}
```

- **Sample Error Response (Invalid Repository Name)**:

```json
{
  "agent": "GitHub Manager Agent",
  "status": "error",
  "message": "Invalid repository name 'invalid repo name!'. Use alphanumeric characters, hyphens, and underscores only.",
  "data": {}
}
```

---

## Running Tests

To run the automated test suite using `pytest`:

```bash
pytest
```
