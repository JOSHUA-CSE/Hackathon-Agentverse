import os
import logging
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# LLM Configuration settings
OLLAMA_BASE_URL: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL: str = os.getenv("OLLAMA_MODEL", "llama3.1:8b")

# Logger configuration
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
logger = logging.getLogger("hackathon_finder_agent")
logger.info(f"Loaded config. OLLAMA_BASE_URL: {OLLAMA_BASE_URL}, OLLAMA_MODEL: {OLLAMA_MODEL}")
