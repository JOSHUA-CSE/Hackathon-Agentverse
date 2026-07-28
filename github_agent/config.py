"""
Configuration module for GitHub Manager Agent.
Loads environment variables using python-dotenv with production fallbacks.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env file from the current directory
BASE_DIR = Path(__file__).resolve().parent
env_path = BASE_DIR / ".env"
load_dotenv(dotenv_path=env_path)


class Config:
    """Application configuration container."""

    OLLAMA_BASE_URL: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    OLLAMA_MODEL: str = os.getenv("OLLAMA_MODEL", "llama3.1:8b")
    GITHUB_TOKEN: str = os.getenv("GITHUB_TOKEN", "your_github_token")
    GITHUB_API: str = os.getenv("GITHUB_API", "https://api.github.com")
    AGENT_NAME: str = "GitHub Manager Agent"
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")


settings = Config()
