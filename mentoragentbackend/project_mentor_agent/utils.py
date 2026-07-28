import json
import re
import time
from typing import Dict, Any, Callable
from project_mentor_agent.config import logger

def parse_json_safely(text: str) -> Dict[str, Any]:
    """
    Cleans up and parses JSON payloads from LLM responses, handle markdown wrappers.
    """
    text = text.strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
        
    # Search for JSON object block
    match = re.search(r"(\{.*})", text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(1))
        except json.JSONDecodeError as e:
            logger.error(f"Regex found block but failed parsing: {e}")
            
    raise ValueError("LLM response did not contain a valid JSON object matching the requested schema.")

# Detailed mock fallbacks for testing when Ollama is offline or model is missing.
CURATED_PROJECT_PLANS: Dict[str, Dict[str, Any]] = {
    "Healthcare": {
        "problem_statement": "Medical staff spend excessive time manual-charting patient files, leading to burnout and records errors.",
        "project_idea": "MediScribe AI - A real-time ambient dictation app that listens to patient-doctor dialogue and drafts clinical charts.",
        "tech_stack": {
            "frontend": "React Native Mobile Client",
            "backend": "FastAPI Service",
            "database": "PostgreSQL with Vault Encryption",
            "ai_framework": "HuggingFace Transformers / LangChain"
        },
        "datasets": [
            "MIMIC-IV Database (PhysioNet)",
            "MedQA Clinical Question Answering Dataset"
        ],
        "apis": [
            "OpenAI Whisper Speech API",
            "AWS Comprehend Medical Entity Extraction API"
        ],
        "architecture": "Mobile audio streaming client communicating via WebSockets to a FastAPI transcription worker node connected to an encrypted records vault.",
        "roadmap": [
            "Phase 1: Build WebSockets pipeline and stream raw PCM audio.",
            "Phase 2: Integrate Whisper translation and custom regex entity-masking rules.",
            "Phase 3: Deploy HIPAA-compliant storage and run user-acceptance trials."
        ],
        "presentation": [
            "Slide 1: Introduction to Clinical Charting Overhead & Doctor Burnout",
            "Slide 2: Ambient Voice Processing: The MediScribe AI Solution",
            "Slide 3: System Pipeline & Audio Streaming Architecture",
            "Slide 4: Live Ambient Audio Charting Simulation Demo",
            "Slide 5: Compliance, Data Privacy & Healthcare Integration"
        ],
        "judge_preparation": [
            "Explain how the application ensures HIPAA compliance and secures patient health information (PHI) in transit.",
            "How does the model handle multi-speaker conversations (overlapping voices of doctor and patient)?",
            "What safety guardrails prevent AI-hallucinated medical diagnosis in the final charts?"
        ],
        "ai_suggestions": [
            "Integrate Whisper API for robust medical jargon transcription.",
            "Utilize Llama3-Medical fine-tuned weights for summarizing records."
        ]
    },
    "Default": {
        "problem_statement": "Developers lose substantial focus switching between code editors and documentation search.",
        "project_idea": "ContextDoc AI - A local context-aware IDE extension that answers developer programming questions offline.",
        "tech_stack": {
            "frontend": "VS Code Extension (TypeScript)",
            "backend": "FastAPI (Python 3.13)",
            "database": "ChromaDB (Vector DB)",
            "ai_framework": "Ollama + Llama3.1:8b"
        },
        "datasets": [
            "CodeSearchNet dataset (GitHub)",
            "HumanEval benchmarks"
        ],
        "apis": [
            "GitHub REST API",
            "Ollama local API"
        ],
        "architecture": "Local-first IDE extension connecting to a lightweight FastAPI server that queries local Ollama instances.",
        "roadmap": [
            "Phase 1: Build basic VS Code extension frame and trigger commands.",
            "Phase 2: Connect extension to FastAPI backend and Ollama query client.",
            "Phase 3: Implement context code-completion using local models."
        ],
        "presentation": [
            "Slide 1: Developer context switching and coding friction",
            "Slide 2: Local AI companion ensuring code privacy",
            "Slide 3: Extension API & local Ollama endpoint pipeline",
            "Slide 4: Live autocomplete code demo",
            "Slide 5: Performance benchmarks & offline capabilities"
        ],
        "judge_preparation": [
            "How does the latency of a local 8B model compare to cloud endpoints?",
            "How do you gather workspace context without blowing up model prompt limits?",
            "How do you measure productivity improvements?"
        ],
        "ai_suggestions": [
            "Use local Llama3.1:8b model via Ollama for code checking.",
            "Use tree-sitter to extract code syntax structure before model prompt construction."
        ]
    }
}
