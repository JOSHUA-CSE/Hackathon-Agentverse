# Submission Validator Agent Backend

An intelligent AI agent backend service built with **FastAPI**, **LangChain**, and **Ollama (`llama3.1:8b`)** for validating hackathon submission artifacts, repository requirements, presentation videos, file formats/sizes, and link reachability before final hackathon submission.

---

## 🚀 Features

- **Required Files Validation**: Verifies presentation slides (PPT), video demo, GitHub repository, documentation, abstract, screenshots, team details, and demo links.
- **GitHub Repository & Visibility Audit**: Verifies URL syntax, repository reachability, public visibility, and presence of `README.md`.
- **AI-Powered README Completeness Assessment**: Evaluates README structure and sections using LangChain + Ollama (`llama3.1:8b`).
- **Video & Presentation Constraints**: Checks video file format, file size against limits (`MAX_VIDEO_SIZE_MB`), and presentation duration (`MAX_PRESENTATION_DURATION`).
- **Link & Reachability Validation**: Asynchronously tests GitHub repository and demo video links for broken URLs using `httpx`.
- **File Naming & Size Checks**: Enforces allowed extensions (`.pdf`, `.pptx`, `.mp4`, etc.) and maximum size thresholds (`MAX_PPT_SIZE_MB`, `MAX_VIDEO_SIZE_MB`).
- **Submission Readiness Score**: Calculates overall completion percentage and generates a structured status table with `✔` / `❌` indicators.
- **Standardized Mandatory Response Envelope**: Guarantees all API outputs and exception handlers follow a unified JSON structure.

---

## 🛠️ Requirements & Tech Stack

- **Language**: Python 3.13
- **Framework**: FastAPI
- **LLM**: Ollama (`llama3.1:8b`)
- **LLM Framework**: LangChain (`langchain-ollama`, `langchain-core`)
- **Validation**: Pydantic v2
- **Configuration**: python-dotenv (`.env`)
- **HTTP Client**: httpx
- **Testing**: pytest
- **Server**: uvicorn

---

## 📦 Installation

1. **Navigate to the Backend Directory**:
   ```bash
   cd SubmissionValidatorBackend
   ```

2. **Create and Activate Virtual Environment**:
   ```bash
   python -m venv venv
   # On Windows (PowerShell):
   .\venv\Scripts\Activate.ps1
   # On Linux/macOS:
   source venv/bin/activate
   ```

3. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Setup Environment Variables**:
   Copy `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```

5. **Ensure Ollama is Running** (Optional for local AI insights):
   ```bash
   ollama run llama3.1:8b
   ```

---

## ⚙️ Environment Variables

Configure settings in `.env`:

| Variable | Default Value | Description |
| :--- | :--- | :--- |
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Base URL for Ollama service |
| `OLLAMA_MODEL` | `llama3.1:8b` | Ollama model identifier |
| `MAX_PPT_SIZE_MB` | `20` | Maximum allowed PPT size in MB |
| `MAX_VIDEO_SIZE_MB` | `200` | Maximum allowed Video size in MB |
| `MAX_PRESENTATION_DURATION` | `5` | Maximum presentation duration in minutes |
| `LOG_LEVEL` | `INFO` | Logging level (`DEBUG`, `INFO`, `WARNING`, `ERROR`) |

---

## 🏃 How to Run

### Run Development Server
```bash
uvicorn app:app --host 0.0.0.0 --port 8000 --reload
```
Alternatively:
```bash
python app.py
```

### Run Tests
```bash
pytest -v test_app.py
```

---

## 📡 API Endpoints

### 1. `GET /health`
Returns service health and configuration details.

#### Sample Response:
```json
{
  "agent": "Submission Validator Agent",
  "status": "success",
  "message": "Service is healthy and operating normally",
  "data": {
    "service": "Submission Validator Agent",
    "status": "healthy",
    "timestamp": "2026-07-28T12:50:00.000000",
    "ollama_config": {
      "base_url": "http://localhost:11434",
      "model": "llama3.1:8b"
    },
    "limits": {
      "max_ppt_size_mb": 20.0,
      "max_video_size_mb": 200.0,
      "max_presentation_duration": 5.0
    }
  }
}
```

---

### 2. `POST /process`
Main validation endpoint for processing hackathon project submissions.

#### Sample Request Payload:
```json
{
  "user_id": "123",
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
      "public": true,
      "readme_present": true
    },
    "documentation": true,
    "abstract": true,
    "screenshots": true,
    "team_details": true,
    "demo_link": "https://youtu.be/example"
  }
}
```

#### Sample Success Response:
```json
{
  "agent": "Submission Validator Agent",
  "status": "success",
  "message": "Submission validation completed",
  "data": {
    "completion_percentage": 100.0,
    "is_ready": true,
    "submission_status": {
      "PPT": "✔",
      "Video": "✔",
      "GitHub": "✔",
      "README": "✔",
      "Documentation": "✔",
      "Abstract": "✔",
      "Screenshots": "✔",
      "Demo Link": "✔",
      "Presentation": "✔",
      "Ready": "100.0%"
    },
    "checklist": [
      {
        "item": "PPT Presentation",
        "status": "PASS",
        "symbol": "✔",
        "details": "PPT file format and size valid"
      },
      ...
    ],
    "ai_insights": {
      "status_verdict": "READY",
      "executive_summary": "Submission score is 100.0%. All checks passed.",
      "priority_actions": [
        "Proceed to final submission portal."
      ],
      "recommendations": [
        "Verify repository link access from an incognito browser window."
      ]
    }
  }
}
```

#### Sample Error Response (e.g. Missing README):
```json
{
  "agent": "Submission Validator Agent",
  "status": "error",
  "message": "README file is missing",
  "data": {
    "completion_percentage": 90.0,
    "is_ready": false,
    "submission_status": {
      "PPT": "✔",
      "Video": "✔",
      "GitHub": "✔",
      "README": "❌ Missing",
      "Documentation": "✔",
      "Abstract": "✔",
      "Screenshots": "✔",
      "Demo Link": "✔",
      "Presentation": "✔",
      "Ready": "90.0%"
    }
  }
}
```

---

## 🔄 Validation Workflow

```mermaid
flowchart TD
    A[POST /process Request] --> B[FastAPI Request Validation]
    B --> C[Submission Validator Service]
    C --> D[1. Required Files Check]
    C --> E[2. GitHub & Visibility Audit]
    C --> F[3. README LLM Analysis]
    C --> G[4. Documentation Audit]
    C --> H[5. Presentation Duration Check]
    C --> I[6. Link Reachability Check via HTTPX]
    C --> J[7. File Naming & Size Checks]
    D & E & F & G & H & I & J --> K[Calculate Readiness % & Checklist]
    K --> L[Generate AI Report via Ollama]
    L --> M[Format JSON Response Envelope]
```

---

## 🔮 Future Enhancements

- Automated deep scanning of GitHub repository commit history and branch permissions.
- Automated OCR / slide count parsing for presentation PPT files.
- Automated transcript & audio analysis of demo videos.
