"""
Configuration module for Registration Automation Agent.
Loads environment variables using python-dotenv with production fallbacks.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env file from the current directory or parent directory
BASE_DIR = Path(__file__).resolve().parent
env_path = BASE_DIR / ".env"
load_dotenv(dotenv_path=env_path)


class Config:
    """Application configuration container."""

    OLLAMA_BASE_URL: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    OLLAMA_MODEL: str = os.getenv("OLLAMA_MODEL", "llama3.1:8b")
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///registration.db")
    AGENT_NAME: str = "Registration Agent"
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")


settings = Config()
