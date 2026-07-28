# AI Project Mentor Agent

A Python backend agent built using **FastAPI**, **Ollama**, and **LangChain** (`langchain-ollama`). It acts as a technical mentor that generates project ideas, architectures, technology stacks, dataset sources, APIs, and development roadmaps based on user domain parameters.

## Project Structure

```
project_mentor_agent/
│── app.py                 # FastAPI entry point
│── service.py             # Business logic
│── prompts.py             # System prompts
│── models.py              # Pydantic models
│── utils.py               # Helper functions
│── config.py              # Environment variables
│── requirements.txt       # Dependencies
│── .env.example           # Config schema
│── README.md              # Documentation
```

---

## Features

1. **Structured Roadmaps**: Recommends problem statements, ideas, architectures, slides flow, judging preparation advice, and AI integrations.
2. **Standardized Responses**: Every response (success, validation error, server error) strictly follows the envelope layout:
   - Success envelope: `{"agent": "Project Mentor Agent", "status": "success", "message": "...", "data": {...}}`
   - Error envelope: `{"agent": "Project Mentor Agent", "status": "error", "message": "...", "data": {...}}`
3. **Execution Metrics**: Utilizes HTTP logging middleware logging:
   - Incoming request path and method.
   - Exact processing duration (seconds).
   - Execution status or failures.
4. **Graceful Fallbacks**: If the Ollama model `llama3.1:8b` is offline, it falls back to a curated local database matching the input domain parameters to guarantee liveness.

---

## Installation & Local Setup

### 1. Setup Virtual Environment
Run standard Python venv commands:
```bash
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # macOS/Linux
```

### 2. Install Dependencies
```bash
pip install -r project_mentor_agent/requirements.txt
```

### 3. Setup Ollama
1. Pull the model locally:
   ```bash
   ollama pull llama3.1:8b
   ```
2. Verify the Ollama server is running on `http://localhost:11434`.

### 4. Configurations
Create `.env` inside `project_mentor_agent/` based on `.env.example`:
```env
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.1:8b
DATABASE_URL=
GITHUB_TOKEN=
```

---

## Running the Server

Start the API server using Uvicorn:
```bash
python -m uvicorn project_mentor_agent.app:app --reload --host 127.0.0.1 --port 8001
```

---

## API Documentation

### 1. Liveness & Health Check
- **Endpoint**: `GET /health`
- **Response**:
  ```json
  {
      "agent": "Project Mentor Agent",
      "status": "success",
      "message": "Service is healthy",
      "data": {}
  }
  ```

### 2. Process Mentor Roadmap
- **Endpoint**: `POST /process`
- **Request Body**:
  ```json
  {
      "user_id": "123",
      "input": {
          "domain": "Healthcare",
          "theme": "AI",
          "difficulty": "Intermediate"
      }
  }
  ```
- **Response**:
  ```json
  {
      "agent": "Project Mentor Agent",
      "status": "success",
      "message": "Project plan generated successfully",
      "data": {
          "problem_statement": "Medical staff spend excessive time manual-charting patient files...",
          "project_idea": "MediScribe AI - A real-time ambient dictation app...",
          "tech_stack": {
              "frontend": "React Native Mobile Client",
              "backend": "FastAPI Service",
              "database": "PostgreSQL with Vault Encryption",
              "ai_framework": "HuggingFace Transformers / LangChain"
          },
          "datasets": [
              "MIMIC-IV Database (PhysioNet)",
              "MedQA Clinical Question Answering Dataset"
          ],
          "apis": [
              "OpenAI Whisper Speech API",
              "AWS Comprehend Medical Entity Extraction API"
          ],
          "architecture": "Mobile audio streaming client communicating via WebSockets...",
          "roadmap": [
              "Phase 1: Build WebSockets pipeline...",
              "Phase 2: Integrate Whisper...",
              "Phase 3: Deploy HIPAA-compliant storage..."
          ],
          "presentation": [
              "Slide 1: Introduction to Clinical Charting Overhead & Doctor Burnout",
              "Slide 2: Ambient Voice Processing..."
          ],
          "judge_preparation": [
              "Explain how the application ensures HIPAA compliance...",
              "How does the model handle multi-speaker conversations?"
          ],
          "ai_suggestions": [
              "Integrate Whisper API for robust medical jargon transcription."
          ]
      }
  }
  ```
