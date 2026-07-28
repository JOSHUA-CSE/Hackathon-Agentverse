import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file if present
BASE_DIR = Path(__file__).resolve().parent
ENV_PATH = BASE_DIR / ".env"
load_dotenv(dotenv_path=ENV_PATH)


class Settings:
    """Application settings loaded from environment variables."""

    AGENT_NAME: str = "Submission Validator Agent"
    OLLAMA_BASE_URL: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    OLLAMA_MODEL: str = os.getenv("OLLAMA_MODEL", "llama3.1:8b")

    # Validation thresholds
    MAX_PPT_SIZE_MB: float = float(os.getenv("MAX_PPT_SIZE_MB", "20"))
    MAX_VIDEO_SIZE_MB: float = float(os.getenv("MAX_VIDEO_SIZE_MB", "200"))
    MAX_PRESENTATION_DURATION: float = float(os.getenv("MAX_PRESENTATION_DURATION", "5"))

    # Allowed extensions
    ALLOWED_PPT_EXTENSIONS: list[str] = [".pdf", ".ppt", ".pptx"]
    ALLOWED_VIDEO_EXTENSIONS: list[str] = [".mp4", ".mov", ".avi", ".mkv", ".webm"]

    # Logging config
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")


settings = Settings()
