import re
import logging
from typing import Any, Dict, Optional, Tuple
from urllib.parse import urlparse
import httpx

from config import settings

logger = logging.getLogger("submission_validator_agent.utils")


def build_success_response(message: str, data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Generates standard success response envelope."""
    return {
        "agent": settings.AGENT_NAME,
        "status": "success",
        "message": message,
        "data": data if data is not None else {}
    }


def build_error_response(message: str, data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Generates standard error response envelope."""
    return {
        "agent": settings.AGENT_NAME,
        "status": "error",
        "message": message,
        "data": data if data is not None else {}
    }


def is_valid_url(url: Optional[str]) -> bool:
    """Validates URL structure and scheme."""
    if not url or not isinstance(url, str):
        return False
    url = url.strip()
    parsed = urlparse(url)
    return bool(parsed.scheme in ("http", "https") and parsed.netloc)


async def check_url_reachability(url: str, timeout: float = 4.0) -> Tuple[bool, str]:
    """Checks if a URL is reachable using httpx AsyncClient."""
    if not is_valid_url(url):
        return False, "Invalid URL format"
    
    try:
        async with httpx.AsyncClient(follow_redirects=True, timeout=timeout) as client:
            response = await client.head(url)
            if response.status_code >= 400:
                # Retry with GET in case HEAD is not allowed
                response = await client.get(url)
            
            if response.status_code < 400:
                return True, f"Reachable (HTTP status {response.status_code})"
            else:
                return False, f"HTTP Error status {response.status_code}"
    except httpx.RequestError as exc:
        logger.warning(f"URL reachability check failed for {url}: {exc}")
        return False, f"Connection failed: {type(exc).__name__}"
    except Exception as exc:
        logger.warning(f"Unexpected error checking URL {url}: {exc}")
        return False, f"Error: {str(exc)}"


def validate_filename_and_extension(filename: Optional[str], allowed_extensions: list[str]) -> Tuple[bool, str]:
    """Validates file naming conventions and allowed extensions."""
    if not filename or not filename.strip():
        return False, "Filename is missing or empty"
    
    filename = filename.strip()
    
    # Check forbidden characters in filenames
    invalid_chars = r'[\\/:*?"<>|]'
    if re.search(invalid_chars, filename):
        return False, "Filename contains invalid characters"

    ext = "." + filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if not ext or ext not in allowed_extensions:
        return False, f"Invalid extension '{ext}'. Allowed: {', '.join(allowed_extensions)}"
    
    return True, "Filename and extension are valid"
