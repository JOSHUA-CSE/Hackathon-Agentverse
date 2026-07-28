# Registration Automation Agent Backend

A production-ready, high-performance Python 3.13 microservice built with **FastAPI**, **Pydantic**, and **LangChain** (`ChatOllama` / `llama3.1:8b`).

This agent forms a key component of the Multi-Agent Hackathon Platform. It operates as an independent backend service that prepares and evaluates hackathon applicants, determining whether a candidate is **"Registration Ready"** prior to formal hackathon registration.

---

## Key Features

- **Sequential 9-Step Validation Workflow**:
  1. Profile completeness check
  2. Email RFC format validation
  3. Phone digit & length validation (10–15 digits)
  4. Team composition & boundary checks (1–5 members)
  5. Document upload verification (Resume, College ID, Abstract)
  6. Dynamic Registration Checklist generation (`✔` / `✘`)
  7. Registration readiness status calculation (`Not Started`, `Incomplete`, `Registration Ready`)
  8. Completion percentage calculation (e.g. `87%`)
  9. Autofill data payload generation for downstream services
- **LLM Project Abstract Review**: Uses Ollama `llama3.1:8b` via LangChain for reviewing project abstract clarity, detecting missing technical details, and generating actionable recommendations.
- **Graceful Fault Tolerance**: Deterministic validations run pure Python logic. If Ollama is offline or timing out, the endpoint continues safely and flags LLM status without failing the request.
- **Strict API Standard**: Enforces unified JSON response wrapper for both success and error responses.

---

## Mandatory Folder Structure

```
registration_agent/
│── app.py             # FastAPI REST endpoints & custom exception handlers
│── service.py         # 9-step sequential business logic pipeline & Ollama integration
│── prompts.py         # System & user prompt templates for LLM abstract review
│── models.py          # Pydantic data schemas for request, response, and validations
│── utils.py           # Helper utilities (email/phone validators, logger, formatters)
│── config.py          # Environment configuration loader via python-dotenv
│── requirements.txt   # Dependency list
│── .env.example       # Example environment configuration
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
DATABASE_URL=sqlite:///registration.db
```

---

## Installation & Setup

1. **Prerequisites**: Python 3.13+ installed on your system.

2. **Install Dependencies**:

   ```bash
   pip install -r requirements.txt
   ```

3. **Start Ollama Service (Optional for LLM Abstract Review)**:

   ```bash
   ollama serve
   ollama run llama3.1:8b
   ```

4. **Run the API Server**:

   From inside the `registration_agent` directory:

   ```bash
   uvicorn app:app --reload --host 0.0.0.0 --port 8000
   ```

---

## Interactive Swagger & OpenAPI Docs

Once the server is running, access the automatic documentation:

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
  "agent": "Registration Agent",
  "status": "success",
  "message": "Agent is healthy",
  "data": {}
}
```

---

### 2. Process Registration Endpoint

- **Method**: `POST`
- **Path**: `/process`
- **Request Body**:

```json
{
  "user_id": "usr_12345",
  "input": {
    "profile": {
      "name": "Alex Mercer",
      "email": "alex.mercer@university.edu",
      "phone": "+19876543210",
      "college": "Stanford University",
      "department": "Computer Science",
      "year": "Junior",
      "github": "https://github.com/alexmercer",
      "linkedin": "https://linkedin.com/in/alexmercer"
    },
    "team": {
      "team_name": "Agentic Innovators",
      "leader": "Alex Mercer",
      "members": ["Sam Taylor", "Jordan Lee"],
      "team_size": 3
    },
    "documents": {
      "resume_uploaded": true,
      "college_id_uploaded": true,
      "project_abstract": "Building a real-time multi-agent system using FastAPI and LangChain to automate hackathon registration validation."
    }
  }
}
```

- **Sample Success Response (`Registration Ready`)**:

```json
{
  "agent": "Registration Agent",
  "status": "success",
  "message": "User is Registration Ready!",
  "data": {
    "user_id": "usr_12345",
    "registration_status": "Registration Ready",
    "completion_percentage": 100.0,
    "completion_percentage_formatted": "100%",
    "is_registration_ready": true,
    "validation_details": {
      "profile": { "is_valid": true, "errors": [] },
      "email": { "is_valid": true, "errors": [] },
      "phone": { "is_valid": true, "errors": [] },
      "team": { "is_valid": true, "errors": [] },
      "documents": { "is_valid": true, "errors": [] }
    },
    "checklist": [
      { "item": "Resume", "status": "✔", "is_valid": true },
      { "item": "College ID", "status": "✔", "is_valid": true },
      { "item": "Email", "status": "✔", "is_valid": true },
      { "item": "Phone", "status": "✔", "is_valid": true },
      { "item": "Project Abstract", "status": "✔", "is_valid": true },
      { "item": "Profile Information", "status": "✔", "is_valid": true },
      { "item": "Team Details", "status": "✔", "is_valid": true }
    ],
    "autofill_data": {
      "name": "Alex Mercer",
      "email": "alex.mercer@university.edu",
      "phone": "+19876543210",
      "college": "Stanford University",
      "department": "Computer Science",
      "year": "Junior",
      "github": "https://github.com/alexmercer",
      "linkedin": "https://linkedin.com/in/alexmercer"
    },
    "project_abstract_review": {
      "summary": "Clear abstract describing multi-agent backend implementation.",
      "strengths": ["Well-defined technical stack", "Clear architectural target"],
      "weaknesses": ["Could elaborate on scaling strategy"],
      "recommendations": ["Include benchmark metrics for LLM latency."],
      "evaluated_by_llm": true,
      "error": null
    },
    "llm_execution_time_seconds": 1.245
  }
}
```

- **Sample Error Response (Invalid Payload Format)**:

```json
{
  "agent": "Registration Agent",
  "status": "error",
  "message": "Invalid payload format: Field required (body -> user_id)",
  "data": {}
}
```

---

## Running Tests

To run the automated test suite using `pytest`:

```bash
pytest
```
