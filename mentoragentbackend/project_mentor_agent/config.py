import os
import logging
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Ollama LLM Configurations
OLLAMA_BASE_URL: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL: str = os.getenv("OLLAMA_MODEL", "llama3.1:8b")

# Future Integration Configurations (optional for now)
DATABASE_URL: str = os.getenv("DATABASE_URL", "")
GITHUB_TOKEN: str = os.getenv("GITHUB_TOKEN", "")

# Configure logging format according to standards
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
logger = logging.getLogger("project_mentor_agent")
logger.info("Project Mentor Agent Config Loaded successfully.")
