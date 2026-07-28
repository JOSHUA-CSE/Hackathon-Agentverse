# 🚀 Hackathon Automation Agent

An AI-powered Multi-Agent System that automates the entire hackathon journey—from discovering suitable hackathons to validating the final submission.

> Built as a modular multi-agent application using Python, FastAPI, Ollama, and Llama 3.1:8B.

---

## 📌 Project Overview

Hackathon Automation Agent helps students and teams:

- 🔍 Find relevant hackathons
- ✅ Check eligibility
- 📝 Automate registration preparation
- 📅 Track deadlines and tasks
- 💡 Generate project ideas and roadmaps
- 📂 Manage GitHub repositories
- ✔️ Validate final submissions

Each functionality is implemented as an independent AI agent and later orchestrated into a single Multi-Agent system.

---

## 🏗️ Architecture

```text
                    User
                      │
                      ▼
          Hackathon Manager Agent
                      │
 ┌─────────┬─────────┬─────────┬─────────┬─────────┬─────────┐
 ▼         ▼         ▼         ▼         ▼         ▼
Finder &  Registration Deadline  Project   GitHub   Submission
Eligibility Automation & Tasks   Mentor    Manager  Validator
```

---

## 🤖 Agents

### 1. Hackathon Finder & Eligibility Agent
- Find hackathons based on skills and interests
- Check eligibility
- Recommend suitable hackathons
- Rank opportunities

---

### 2. Registration Automation Agent
- Validate registration details
- Verify required documents
- Generate registration checklist
- Track registration status

---

### 3. Deadline & Task Management Agent
- Manage hackathon timeline
- Assign team tasks
- Monitor progress
- Track important deadlines

---

### 4. AI Project Mentor Agent
- Suggest project ideas
- Recommend technology stack
- Generate development roadmap
- Assist in planning

---

### 5. GitHub Manager Agent
- Organize project repository
- Generate README
- Create milestones and issues
- Maintain project documentation

---

### 6. Submission Validator Agent
- Validate required files
- Check GitHub repository
- Verify documentation
- Ensure submission readiness

---

## 🛠️ Tech Stack

### Backend
- Python 3.13
- FastAPI
- Ollama
- Llama 3.1:8B
- LangChain
- Pydantic
- Uvicorn

### Frontend (Integration Phase)
- React.js
- Vite
- Tailwind CSS
- Axios

### Version Control
- Git
- GitHub

---

## 📁 Repository Structure

```
Hackathon-Automation-Agent/

│── backend/
│   ├── finder_agent/
│   ├── registration_agent/
│   ├── deadline_agent/
│   ├── mentor_agent/
│   ├── github_manager_agent/
│   ├── submission_validator_agent/
│   └── manager_agent/          # Integration Phase
│
├── frontend/                   # Integration Phase
│
├── docs/
│
├── README.md
└── .gitignore
```

---

## 🌿 Git Branch Strategy

| Branch | Purpose |
|---------|---------|
| `main` | Stable production code |
| `develop` | Integration branch |
| `feature/finder-eligibility` | Finder & Eligibility Agent |
| `feature/registration` | Registration Agent |
| `feature/deadline-task` | Deadline Agent |
| `feature/project-mentor` | Project Mentor Agent |
| `feature/github-manager` | GitHub Manager Agent |
| `feature/submission-validator` | Submission Validator Agent |

---

## 👥 Team Workflow

Each team member develops **backend APIs only** for their assigned agents.

The final integration consists of:

- Hackathon Manager Agent
- React Frontend
- Multi-Agent orchestration
- End-to-end testing

---

## 🚧 Project Status

Current Phase:

- [x] Repository Setup
- [ ] Backend Agent Development
- [ ] Multi-Agent Integration
- [ ] Frontend Development
- [ ] Testing
- [ ] Final Deployment
## 📄 License

This project is developed for educational and hackathon purposes.