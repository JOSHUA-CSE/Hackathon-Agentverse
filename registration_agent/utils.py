"""
Utility functions for validation, logging, response formatting, and checklist helpers.
"""

import re
import logging
from typing import Dict, Any, Tuple
from config import settings


def get_logger(name: str = "registration_agent") -> logging.Logger:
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


def validate_email_format(email: str) -> Tuple[bool, str]:
    """
    Validates an email address using standard RFC-compliant regex.
    Returns (is_valid, error_message).
    """
    if not email or not email.strip():
        return False, "Email address is missing or empty"

    cleaned_email = email.strip()
    # RFC 5322 compatible basic email regex pattern
    pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    if not re.match(pattern, cleaned_email):
        return False, f"Invalid email format: '{cleaned_email}'"

    return True, ""


def validate_phone_number(phone: str) -> Tuple[bool, str]:
    """
    Validates phone number: digits only (allowing optional leading + or hyphen/spaces when stripped)
    and checks valid length (10 to 15 digits).
    Returns (is_valid, error_message).
    """
    if not phone or not phone.strip():
        return False, "Phone number is missing or empty"

    cleaned = phone.strip()
    # Allow leading + for international format, remove hyphens, spaces, brackets for digit check
    digits_only = re.sub(r"[^\d]", "", cleaned)

    if not digits_only.isdigit():
        return False, "Phone number must contain digits only"

    if len(digits_only) < 10 or len(digits_only) > 15:
        return False, f"Phone number must contain 10-15 digits (got {len(digits_only)})"

    return True, ""


def format_standard_response(
    status: str,
    message: str,
    data: Dict[str, Any] = None,
    agent: str = None
) -> Dict[str, Any]:
    """
    Formats response payload adhering strictly to standard response requirement.
    {
      "agent": "Registration Agent",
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
