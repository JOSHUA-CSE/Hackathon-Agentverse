"""
Service layer for GitHub Manager Agent.
Implements 9-step processing workflow, deterministic rules, issue assignment, and Ollama LLM integration.
"""

import json
import time
from typing import Dict, Any, List, Tuple
from config import settings
from models import (
    ProcessInput,
    ProcessRequest,
    RepositoryInfo,
    Milestone,
    Issue,
    ProgressTracker,
    ProjectDocumentation,
    ProcessResultData,
)
from utils import (
    validate_repository_name,
    format_branch_name,
    generate_default_folders,
    get_logger,
)
from prompts import (
    SYSTEM_PROMPT,
    README_PROMPT_TEMPLATE,
    DOCUMENTATION_PROMPT_TEMPLATE,
)

logger = get_logger("service")


def validate_repository(input_data: ProcessInput) -> Dict[str, Any]:
    """
    Step 1: Validate Repository Information.
    Checks repository_name format, description presence, visibility, and team members.
    """
    errors: List[str] = []

    # Validate name
    is_valid_name, name_err = validate_repository_name(input_data.repository_name)
    if not is_valid_name:
        errors.append(name_err)

    # Validate description
    if not input_data.description or not input_data.description.strip():
        errors.append("Repository description is missing or empty")

    # Validate visibility
    if input_data.visibility.lower() not in ["public", "private"]:
        errors.append(f"Invalid visibility '{input_data.visibility}'. Must be 'public' or 'private'")

    # Validate team members
    if not input_data.team_members:
        errors.append("Team members list cannot be empty")

    is_valid = len(errors) == 0
    return {
        "is_valid": is_valid,
        "errors": errors,
    }


def generate_project_structure(project_type: str = "FastAPI") -> List[str]:
    """
    Step 2: Generate Repository Structure.
    Returns standard folder tree list.
    """
    logger.info(f"Generating project directory structure for project_type='{project_type}'")
    return generate_default_folders()


def generate_readme(input_data: ProcessInput) -> Tuple[str, float]:
    """
    Step 3: Generate README file content using Ollama (with fallback template).
    Returns (readme_markdown_text, execution_time_seconds).
    """
    start_time = time.time()
    try:
        from langchain_ollama import ChatOllama
        from langchain_core.messages import SystemMessage, HumanMessage

        llm = ChatOllama(
            base_url=settings.OLLAMA_BASE_URL,
            model=settings.OLLAMA_MODEL,
            temperature=0.3,
            timeout=15.0
        )

        features_str = ", ".join(input_data.features) if input_data.features else "Standard hackathon features"
        team_str = ", ".join(input_data.team_members) if input_data.team_members else "Hackathon Team"

        prompt_text = README_PROMPT_TEMPLATE.format(
            repo_name=input_data.repository_name,
            description=input_data.description,
            project_type=input_data.project_type or "FastAPI",
            features=features_str,
            team_members=team_str
        )

        messages = [
            SystemMessage(content=SYSTEM_PROMPT),
            HumanMessage(content=prompt_text)
        ]

        logger.info(f"Generating README via LLM ({settings.OLLAMA_MODEL})...")
        response = llm.invoke(messages)
        exec_time = round(time.time() - start_time, 3)

        readme_text = response.content
        if isinstance(readme_text, list):
            readme_text = "".join([str(c) for c in readme_text])

        return str(readme_text).strip(), exec_time

    except Exception as ex:
        exec_time = round(time.time() - start_time, 3)
        logger.warning(f"Ollama LLM README generation offline/failed: {str(ex)}")

        # Fallback Markdown README template
        features_list = "\n".join([f"- {f}" for f in (input_data.features or ["Feature 1", "Feature 2"])])
        team_list = ", ".join(input_data.team_members or ["Lead Developer"])

        fallback_readme = f"""# {input_data.repository_name}

{input_data.description}

## 🚀 Features
{features_list}

## 🛠️ Tech Stack
- **Framework**: {input_data.project_type or "FastAPI / Python 3.13"}
- **AI Agent**: Ollama (`{settings.OLLAMA_MODEL}`) & LangChain
- **Team**: {team_list}

## 📁 Repository Structure
```
/src        - Main source code
/backend    - Backend API service
/frontend   - Frontend web client
/docs       - Project documentation
/assets     - Media and assets
/tests      - Automated test suite
/scripts    - Utility scripts
```

## ⚙️ Installation & Setup
```bash
pip install -r requirements.txt
uvicorn app:app --reload
```

## 📜 License
MIT License
"""
        return fallback_readme, exec_time


def generate_milestones(input_data: ProcessInput) -> List[Milestone]:
    """
    Step 4: Generate GitHub Milestones.
    """
    logger.info("Generating GitHub milestones...")
    return [
        Milestone(
            title="Planning & Requirements",
            description="Project setup, repository configuration, and architecture design.",
            due_date="Phase 1"
        ),
        Milestone(
            title="Backend Development",
            description="Core API development, data models, service layer, and database integration.",
            due_date="Phase 2"
        ),
        Milestone(
            title="Integration & Features",
            description="Connecting feature modules, third-party services, and multi-agent handlers.",
            due_date="Phase 3"
        ),
        Milestone(
            title="Testing & QA",
            description="Automated unit testing, end-to-end endpoint verification, and bug fixes.",
            due_date="Phase 4"
        ),
        Milestone(
            title="Deployment & Submission",
            description="Final build validation, documentation generation, and production deployment.",
            due_date="Phase 5"
        ),
    ]


def generate_issues(input_data: ProcessInput) -> List[Issue]:
    """
    Step 5: Generate GitHub Issues based on features and core setup.
    """
    logger.info("Generating GitHub issues...")
    issues: List[Issue] = []

    # Baseline system setup issues
    baseline_tasks = [
        ("Configure Project Repository & Environment", "Set up folder structure, python virtual environment, and .env configuration.", "High", ["setup", "config"]),
        ("Implement Logging & Error Handling", "Configure standard python logging and global API exception handlers.", "Medium", ["backend", "utils"]),
        ("Write Automated Unit Tests", "Implement pytest suite for all endpoints and business logic validation.", "High", ["testing", "qa"]),
    ]

    for title, desc, priority, labels in baseline_tasks:
        issues.append(Issue(
            title=title,
            description=desc,
            assignee="Unassigned",
            priority=priority,
            labels=labels
        ))

    # Feature-driven issues
    features = input_data.features or ["Authentication", "Registration", "GitHub Manager"]
    for feature in features:
        issues.append(Issue(
            title=f"Implement {feature} Feature",
            description=f"Develop core logic, API endpoints, Pydantic models, and integration tests for {feature}.",
            assignee="Unassigned",
            priority="High",
            labels=["feature", "enhancement"]
        ))

    return issues


def assign_issues(issues: List[Issue], team_members: List[str]) -> List[Issue]:
    """
    Step 6: Assign Issues evenly round-robin among team members.
    """
    if not team_members:
        logger.warning("No team members provided for issue assignment")
        return issues

    assigned_issues: List[Issue] = []
    num_members = len(team_members)

    for idx, issue in enumerate(issues):
        assigned_member = team_members[idx % num_members]
        issue.assignee = assigned_member
        assigned_issues.append(issue)

    logger.info(f"Assigned {len(assigned_issues)} issues across {num_members} team members")
    return assigned_issues


def suggest_branch_names(features: List[str]) -> List[str]:
    """
    Step 7: Suggest Branch Naming strategies following Git conventions.
    """
    branches = ["main", "develop"]

    # Feature branches
    target_features = features or ["Authentication", "Registration", "GitHub Manager"]
    for feature in target_features:
        branch = format_branch_name(feature, prefix="feature")
        if branch not in branches:
            branches.append(branch)

    # Standard utility branches
    branches.extend(["bugfix/login", "hotfix/api"])

    return branches


def track_progress(issues: List[Issue], milestones: List[Milestone]) -> ProgressTracker:
    """
    Step 8: Track Project Progress metrics.
    """
    total = len(issues)
    completed = sum(1 for i in issues if i.state.lower() == "closed")
    milestones_count = len(milestones)

    completion_pct = (completed / total * 100.0) if total > 0 else 0.0

    return ProgressTracker(
        total_issues=total,
        completed_issues=completed,
        milestones=milestones_count,
        completion=round(completion_pct, 2)
    )


def generate_documentation(input_data: ProcessInput) -> Tuple[ProjectDocumentation, float]:
    """
    Step 9: Generate Documentation (Architecture & Workflow) using LLM / Fallback.
    Returns (ProjectDocumentation, execution_time_seconds).
    """
    start_time = time.time()
    try:
        from langchain_ollama import ChatOllama
        from langchain_core.messages import SystemMessage, HumanMessage

        llm = ChatOllama(
            base_url=settings.OLLAMA_BASE_URL,
            model=settings.OLLAMA_MODEL,
            temperature=0.2,
            format="json",
            timeout=15.0
        )

        prompt = DOCUMENTATION_PROMPT_TEMPLATE.format(
            repo_name=input_data.repository_name,
            description=input_data.description,
            project_type=input_data.project_type or "FastAPI",
            features=", ".join(input_data.features or [])
        )

        messages = [
            SystemMessage(content=SYSTEM_PROMPT),
            HumanMessage(content=prompt)
        ]

        logger.info("Generating project documentation via LLM...")
        response = llm.invoke(messages)
        exec_time = round(time.time() - start_time, 3)

        raw_content = response.content
        if isinstance(raw_content, list):
            raw_content = "".join([str(c) for c in raw_content])

        data = json.loads(raw_content)
        return ProjectDocumentation(
            architecture=data.get("architecture", "Multi-Agent System Architecture"),
            development_workflow=data.get("development_workflow", "Gitflow Workflow")
        ), exec_time

    except Exception as ex:
        exec_time = round(time.time() - start_time, 3)
        logger.warning(f"Ollama LLM documentation generation offline/failed: {str(ex)}")

        # Fallback Documentation
        fallback_doc = ProjectDocumentation(
            architecture=f"Microservice architecture based on {input_data.project_type or 'FastAPI'}. Exposes REST APIs called by orchestrator agent.",
            development_workflow="Gitflow strategy: main (production), develop (integration), feature/* (feature development), bugfix/* (bug fixes)."
        )
        return fallback_doc, exec_time


def process_project(request: ProcessRequest) -> ProcessResultData:
    """
    Main Orchestrator Method.
    Executes the 9 steps sequentially.
    """
    inp = request.input
    logger.info(f"Processing GitHub project request for user_id='{request.user_id}', repo='{inp.repository_name}'")

    # Step 1: Validate Repository
    val = validate_repository(inp)
    if not val["is_valid"]:
        err_msg = "; ".join(val["errors"])
        raise ValueError(err_msg)

    # Step 2: Generate Structure
    structure = generate_project_structure(inp.project_type or "FastAPI")

    # Step 3: Generate README
    readme_content, readme_time = generate_readme(inp)

    # Step 4: Generate Milestones
    milestones = generate_milestones(inp)

    # Step 5: Generate Issues
    raw_issues = generate_issues(inp)

    # Step 6: Assign Issues
    assigned_issues = assign_issues(raw_issues, inp.team_members)

    # Step 7: Suggest Branches
    branches = suggest_branch_names(inp.features or [])

    # Step 8: Track Progress
    progress = track_progress(assigned_issues, milestones)

    # Step 9: Generate Documentation
    docs, docs_time = generate_documentation(inp)

    total_llm_time = round(readme_time + docs_time, 3)

    result = ProcessResultData(
        repository=RepositoryInfo(
            name=inp.repository_name,
            visibility=inp.visibility,
            description=inp.description
        ),
        project_structure=structure,
        readme=readme_content,
        milestones=milestones,
        issues=assigned_issues,
        branches=branches,
        progress=progress,
        documentation=docs,
        llm_execution_time_seconds=total_llm_time
    )

    logger.info(f"Successfully processed repo '{inp.repository_name}'. Total LLM time: {total_llm_time}s")
    return result
