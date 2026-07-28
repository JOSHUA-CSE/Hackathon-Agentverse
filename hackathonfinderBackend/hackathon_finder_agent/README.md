# Hackathon Finder & Eligibility Agent

A Senior Python backend agent built using **FastAPI**, **Ollama**, and **LangChain**. It fetches active live hackathons dynamically from Devpost, combines them with curated mock/scraped listings from platforms like Unstop, checks student eligibility rules (year, mode, country, documents) using `llama3.1:8b`, and ranks them according to user profile interests and deadlines.

## Features

1. **Live Hackathon Fetching**: Dynamically fetches active events from Devpost's internal endpoints.
2. **HTML Text Extraction**: Extracts text context from dynamic rules pages concurrently using `asyncio.gather`.
3. **LLM Analysis & Eligibility Checking**: Uses Ollama `llama3.1:8b` via LangChain (with robust direct HTTP connection fallback) to verify:
   - Student year restrictions (e.g., Year 1 to 5)
   - Country participation restrictions (e.g., India/USA)
   - Team size rules
   - Document requirements
4. **Ranking & Suitability**: Ranks recommendations by matching theme against user interests, technical skills, eligibility, and submission deadline proximity.
5. **Robust Validation & Custom Error Responses**: Validates parameters using Pydantic, transforming errors into custom HTTP 400 Bad Request responses.

---

## Tech Stack

- Python 3.13
- FastAPI
- Ollama & Llama 3.1 (8B)
- LangChain
- Pydantic v2
- Uvicorn
- python-dotenv
- httpx

---

## Installation & Setup

### 1. Clone & Set Up Directory
Ensure your python virtual environment is initialized in the workspace:
```bash
python -m venv venv
venv\Scripts\activate  # On Windows
source venv/bin/activate  # On Linux/macOS
```

### 2. Install Dependencies
Install all required libraries specified in the agent's requirements:
```bash
pip install -r hackathon_finder_agent/requirements.txt
```

### 3. Initialize Ollama & Pull Model
1. Install [Ollama](https://ollama.com/) if you haven't already.
2. Start the Ollama local service.
3. Open a terminal and download the required Llama 3.1 model:
   ```bash
   ollama pull llama3.1:8b
   ```
4. Verify the model is running:
   ```bash
   ollama list
   ```

### 4. Configure Environment Variables
Copy `.env.example` to `.env` inside `hackathon_finder_agent/`:
```bash
cp hackathon_finder_agent/.env.example hackathon_finder_agent/.env
```
Ensure the configurations in `.env` are correct:
```env
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.1:8b
```

---

## Running the Application

Start the FastAPI application server locally using Uvicorn:
```bash
python -m uvicorn hackathon_finder_agent.app:app --reload --host 127.0.0.1 --port 8000
```
The server will start running at `http://127.0.0.1:8000`.

---

## Endpoint API Documentation

### 1. Root Endpoint
- **Method**: `GET /`
- **Response**:
  ```json
  {
      "message": "Hackathon Finder Agent Running"
  }
  ```

### 2. Health Check
- **Method**: `GET /health`
- **Response**:
  ```json
  {
      "status": "healthy"
  }
  ```

### 3. Process Recommendations & Eligibility
- **Method**: `POST /process`
- **Request Body**:
  ```json
  {
      "name": "John",
      "college": "ABC Engineering College",
      "year": 3,
      "country": "India",
      "skills": ["Python", "AI", "Machine Learning"],
      "interests": ["Healthcare", "Education"],
      "preferred_mode": "Online"
  }
  ```
- **Response**:
  ```json
  {
      "agent": "Hackathon Finder & Eligibility Agent",
      "status": "success",
      "message": "Hackathons Found",
      "data": {
          "eligible": true,
          "recommendations": [
              {
                  "name": "Build with Gemini XPRIZE",
                  "theme": "Machine Learning/AI, Education, Productivity",
                  "description": "Live hackathon organized by XPRIZE.",
                  "team_size": "Individual or Team",
                  "registration_deadline": "May 19 - Aug 17, 2026",
                  "mode": "Online",
                  "prize": "$2,000,000 in prizes",
                  "registration_link": "https://xprize.devpost.com/",
                  "eligible": true,
                  "reasons": [
                      "Year 3 meets the open student registration criteria.",
                      "Mode matches student preference of Online.",
                      "Themes match user interest in AI & Education.",
                      "India is not excluded from U.S. export sanction lists mentioned in rules."
                  ]
              }
          ]
      }
  }
  ```
