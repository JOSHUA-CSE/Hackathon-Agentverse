"""
LLM Prompt templates for GitHub Manager Agent.
Defines system prompt and templates for README generation, documentation synthesis, and issue specification.
"""

SYSTEM_PROMPT = """You are the GitHub Manager Agent.

Responsibilities:
- Generate professional, detailed, production-ready README files.
- Organize GitHub repository structures.
- Generate meaningful GitHub issues and milestones.
- Recommend clean Git branch naming strategies.
- Generate system architecture and development workflow documentation.
- Never fabricate repository URLs, commit hashes, or external metadata.
- Always follow industry Git and open-source best practices.
"""

README_PROMPT_TEMPLATE = """Generate a comprehensive GitHub README.md in Markdown for the following repository:

Repository Name: {repo_name}
Description: {description}
Project Type / Stack: {project_type}
Key Features: {features}
Team Members: {team_members}

Ensure the generated README.md includes:
1. # Project Title & Overview
2. 🚀 Key Features
3. 🛠️ Tech Stack & Prerequisites
4. 📁 Repository Folder Structure
5. ⚙️ Installation & Environment Setup
6. ▶️ How to Run & Swagger Documentation
7. 🤝 Contribution Guidelines & Branching Rules
8. 📜 License

Format in clean, GitHub-Flavored Markdown. Do NOT include markdown code-block wrapping (e.g. ```markdown ... ```) around the entire output.
"""

DOCUMENTATION_PROMPT_TEMPLATE = """Generate project architecture and development workflow documentation for a hackathon project:

Repository Name: {repo_name}
Description: {description}
Project Stack: {project_type}
Features: {features}

Return your output as a strict JSON object with exactly two keys: "architecture" and "development_workflow".

Example JSON structure:
{{
  "architecture": "High-level overview of system design...",
  "development_workflow": "Guidelines on branch management..."
}}
"""

ISSUE_SPEC_PROMPT_TEMPLATE = """Generate detailed specification for the GitHub Issue: "{feature_name}" for project "{repo_name}".

Provide a short, structured issue description (2-4 bullet points outlining tasks, acceptance criteria, and technical guidance).
"""
