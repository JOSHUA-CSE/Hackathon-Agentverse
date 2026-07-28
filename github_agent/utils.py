"""
Utility functions for repository name validation, branch name formatting, directory tree generation, and response builders.
"""

import re
import logging
from typing import Dict, Any, List, Tuple
from config import settings


def get_logger(name: str = "github_manager_agent") -> logging.Logger:
    """Configures and returns a standardized logger."""
    logger = logging.getLogger(name)
    if not logger.handlers:
        logger.setLevel(getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO))
        handler = logging.StreamHandler()
        formatter = logging.Formatter(
            "[%(asctime)s] [%(levelname)s] [%(name)s]: %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
    return logger


logger = get_logger("utils")


def validate_repository_name(name: str) -> Tuple[bool, str]:
    """
    Validates GitHub repository name rules:
    - Alphanumeric, hyphens, underscores only.
    - Non-empty, 1-100 chars long.
    """
    if not name or not name.strip():
        return False, "Repository name is required and cannot be empty"

    cleaned = name.strip()
    pattern = r"^[a-zA-Z0-9._-]+$"
    if not re.match(pattern, cleaned):
        return False, f"Invalid repository name '{cleaned}'. Use alphanumeric characters, hyphens, and underscores only."

    if len(cleaned) > 100:
        return False, f"Repository name is too long ({len(cleaned)} chars). Max limit is 100."

    return True, ""


def format_branch_name(feature: str, prefix: str = "feature") -> str:
    """
    Converts feature title to valid Git branch name format.
    Example: 'Authentication API' -> 'feature/authentication-api'
    """
    if not feature or not feature.strip():
        return f"{prefix}/unnamed-task"

    clean_feature = re.sub(r"[^\w\s-]", "", feature.strip().lower())
    kebab = re.sub(r"[-\s]+", "-", clean_feature).strip("-")
    return f"{prefix}/{kebab}"


def generate_default_folders() -> List[str]:
    """
    Generates default repository folder structure according to specifications.
    """
    return [
        "/src",
        "/backend",
        "/frontend",
        "/docs",
        "/assets",
        "/tests",
        "/scripts"
    ]


def format_standard_response(
    status: str,
    message: str,
    data: Dict[str, Any] = None,
    agent: str = None
) -> Dict[str, Any]:
    """
    Formats standard response payload:
    {
      "agent": "GitHub Manager Agent",
      "status": "success" | "error",
      "message": "...",
      "data": {}
    }
    """
    if data is None:
        data = {}
    return {
        "agent": agent or settings.AGENT_NAME,
        "status": status,
        "message": message,
        "data": data
    }
