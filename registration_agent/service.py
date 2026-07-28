"""
Service layer containing all core business logic for the Registration Automation Agent.
Executes the sequential 9-step processing workflow.
"""

import json
import time
from typing import Dict, Any, List, Tuple
from config import settings
from models import (
    ProfileInput,
    TeamInput,
    DocumentsInput,
    ProcessInput,
    ProcessRequest,
    ChecklistItem,
    AbstractReview,
    AutofillData,
    ValidationDetail,
    ProcessResultData,
)
from utils import (
    validate_email_format,
    validate_phone_number,
    get_logger,
)
from prompts import SYSTEM_PROMPT, ABSTRACT_REVIEW_PROMPT_TEMPLATE

logger = get_logger("service")


def validate_profile(profile: ProfileInput) -> Dict[str, Any]:
    """
    Step 1: Validate Profile.
    Checks required fields and missing values.
    """
    required_fields = ["name", "email", "phone", "college", "department", "year"]
    optional_fields = ["github", "linkedin"]

    missing_fields: List[str] = []
    errors: List[str] = []

    profile_dict = profile.model_dump()

    for field in required_fields:
        val = profile_dict.get(field)
        if not val or not str(val).strip():
            missing_fields.append(field)
            errors.append(f"Profile field '{field}' is required and missing")

    # Optional fields warnings (logged but non-blocking)
    for field in optional_fields:
        val = profile_dict.get(field)
        if not val or not str(val).strip():
            logger.debug(f"Optional profile field '{field}' is empty.")

    is_valid = len(missing_fields) == 0
    return {
        "is_valid": is_valid,
        "missing_fields": missing_fields,
        "errors": errors,
    }


def validate_email(email: str) -> Dict[str, Any]:
    """
    Step 2: Validate Email.
    Checks proper email formatting using RFC standards.
    """
    is_valid, err_msg = validate_email_format(email)
    errors = [err_msg] if err_msg else []
    return {
        "is_valid": is_valid,
        "errors": errors,
    }


def validate_phone(phone: str) -> Dict[str, Any]:
    """
    Step 3: Validate Phone.
    Ensures digits only and valid length (10-15 digits).
    """
    is_valid, err_msg = validate_phone_number(phone)
    errors = [err_msg] if err_msg else []
    return {
        "is_valid": is_valid,
        "errors": errors,
    }


def validate_team(team: TeamInput) -> Dict[str, Any]:
    """
    Step 4: Validate Team.
    Checks team name, leader presence, and valid team member size bounds (min 1, max 5).
    """
    errors: List[str] = []

    if not team.team_name or not team.team_name.strip():
        errors.append("Team name is missing")

    if not team.leader or not team.leader.strip():
        errors.append("Team leader is missing")

    # Team size rules: Minimum 1 member (or 1 total size), Maximum 5 members
    actual_size = team.team_size
    if actual_size <= 0 and team.members:
        actual_size = len(team.members)

    if actual_size < 1:
        errors.append(f"Invalid team size: {actual_size}. Minimum team size is 1 member.")
    elif actual_size > 5:
        errors.append(f"Invalid team size: {actual_size}. Maximum team size allowed is 5 members.")

    is_valid = len(errors) == 0
    return {
        "is_valid": is_valid,
        "team_size": actual_size,
        "errors": errors,
    }


def validate_documents(documents: DocumentsInput) -> Dict[str, Any]:
    """
    Step 5: Validate Documents.
    Checks resume upload, college ID upload, and project abstract presence.
    """
    errors: List[str] = []

    if not documents.resume_uploaded:
        errors.append("Resume has not been uploaded")

    if not documents.college_id_uploaded:
        errors.append("College ID has not been uploaded")

    if not documents.project_abstract or not documents.project_abstract.strip():
        errors.append("Project abstract is missing or empty")

    is_valid = len(errors) == 0
    return {
        "is_valid": is_valid,
        "resume_uploaded": documents.resume_uploaded,
        "college_id_uploaded": documents.college_id_uploaded,
        "abstract_present": bool(documents.project_abstract and documents.project_abstract.strip()),
        "errors": errors,
    }


def generate_checklist(
    profile_val: Dict[str, Any],
    email_val: Dict[str, Any],
    phone_val: Dict[str, Any],
    team_val: Dict[str, Any],
    docs_val: Dict[str, Any],
    documents: DocumentsInput
) -> List[ChecklistItem]:
    """
    Step 6: Generate Registration Checklist.
    Returns checklist items with symbols (✔ / ✘) and boolean states.
    """
    items = [
        ("Resume", docs_val.get("resume_uploaded", False)),
        ("College ID", docs_val.get("college_id_uploaded", False)),
        ("Email", email_val.get("is_valid", False)),
        ("Phone", phone_val.get("is_valid", False)),
        ("Project Abstract", docs_val.get("abstract_present", False)),
        ("Profile Information", profile_val.get("is_valid", False)),
        ("Team Details", team_val.get("is_valid", False)),
    ]

    checklist: List[ChecklistItem] = []
    for item_name, is_ok in items:
        symbol = "✔" if is_ok else "✘"
        checklist.append(ChecklistItem(item=item_name, status=symbol, is_valid=is_ok))

    return checklist


def calculate_completion(checklist: List[ChecklistItem]) -> Tuple[float, str]:
    """
    Step 7 & 8: Calculate Completion Percentage.
    Returns (percentage_float, formatted_percentage_str).
    """
    if not checklist:
        return 0.0, "0%"

    total_items = len(checklist)
    passed_items = sum(1 for item in checklist if item.is_valid)

    pct = (passed_items / total_items) * 100.0
    formatted = f"{round(pct)}%"

    return round(pct, 2), formatted


def calculate_registration_status(
    completion_pct: float,
    all_validations_passed: bool
) -> str:
    """
    Step 7: Calculate Registration Status.
    Possible values: "Not Started", "Incomplete", "Registration Ready".
    """
    if completion_pct == 0:
        return "Not Started"
    elif completion_pct == 100.0 and all_validations_passed:
        return "Registration Ready"
    else:
        return "Incomplete"


def generate_autofill(profile: ProfileInput) -> AutofillData:
    """
    Step 9: Generate Autofill Data.
    Returns clean, reusable user registration information.
    """
    return AutofillData(
        name=profile.name or "",
        email=profile.email or "",
        phone=profile.phone or "",
        college=profile.college or "",
        department=profile.department or "",
        year=profile.year or "",
        github=profile.github or "",
        linkedin=profile.linkedin or "",
    )


def review_project_abstract(project_abstract: str) -> Tuple[AbstractReview, float]:
    """
    Uses Ollama (via LangChain ChatOllama) for Project Abstract Analysis ONLY.
    Returns (AbstractReview, execution_time_seconds).
    Handles offline Ollama gracefully with fallback response.
    """
    start_time = time.time()

    if not project_abstract or not project_abstract.strip():
        exec_time = round(time.time() - start_time, 3)
        return AbstractReview(
            summary="No project abstract was provided for evaluation.",
            strengths=[],
            weaknesses=["Project abstract is missing."],
            recommendations=["Submit a detailed project abstract outlining the problem, solution, and tech stack."],
            evaluated_by_llm=False
        ), exec_time

    try:
        from langchain_ollama import ChatOllama
        from langchain_core.messages import SystemMessage, HumanMessage

        llm = ChatOllama(
            base_url=settings.OLLAMA_BASE_URL,
            model=settings.OLLAMA_MODEL,
            temperature=0.2,
            format="json",
            timeout=15.0  # Avoid blocking indefinitely
        )

        messages = [
            SystemMessage(content=SYSTEM_PROMPT),
            HumanMessage(content=ABSTRACT_REVIEW_PROMPT_TEMPLATE.format(project_abstract=project_abstract))
        ]

        logger.info(f"Executing LLM abstract review using model '{settings.OLLAMA_MODEL}' at '{settings.OLLAMA_BASE_URL}'")
        response = llm.invoke(messages)
        exec_time = round(time.time() - start_time, 3)

        raw_content = response.content
        if isinstance(raw_content, list):
            raw_content = "".join([str(c) for c in raw_content])

        parsed_data = json.loads(raw_content)

        return AbstractReview(
            summary=parsed_data.get("summary", "Abstract evaluation completed."),
            strengths=parsed_data.get("strengths", []),
            weaknesses=parsed_data.get("weaknesses", []),
            recommendations=parsed_data.get("recommendations", []),
            evaluated_by_llm=True
        ), exec_time

    except Exception as ex:
        exec_time = round(time.time() - start_time, 3)
        logger.warning(f"Ollama LLM execution unsuccesful or unavailable: {str(ex)}")

        # Fallback when LLM is unavailable or times out
        return AbstractReview(
            summary="Project abstract received. (LLM automated review service currently offline).",
            strengths=["Abstract content submitted successfully."],
            weaknesses=["LLM feedback unavailable during offline status."],
            recommendations=["Ensure project abstract clearly describes problem statement, target audience, and architecture."],
            evaluated_by_llm=False,
            error=f"Ollama unavailable at {settings.OLLAMA_BASE_URL}: {str(ex)}"
        ), exec_time


def process_registration(request: ProcessRequest) -> ProcessResultData:
    """
    Main Orchestrator Method.
    Executes all 9 steps sequentially for incoming request payload.
    """
    user_id = request.user_id
    inp = request.input

    logger.info(f"Processing registration request for user_id='{user_id}'")

    # Step 1: Validate Profile
    profile_val = validate_profile(inp.profile)

    # Step 2: Validate Email
    email_val = validate_email(inp.profile.email)

    # Step 3: Validate Phone
    phone_val = validate_phone(inp.profile.phone)

    # Step 4: Validate Team
    team_val = validate_team(inp.team)

    # Step 5: Validate Documents
    docs_val = validate_documents(inp.documents)

    # Step 6: Generate Registration Checklist
    checklist = generate_checklist(
        profile_val, email_val, phone_val, team_val, docs_val, inp.documents
    )

    # Step 7 & 8: Calculate Completion Percentage
    completion_pct, completion_pct_fmt = calculate_completion(checklist)

    # Determine overall validation success
    all_validations_passed = all([
        profile_val["is_valid"],
        email_val["is_valid"],
        phone_val["is_valid"],
        team_val["is_valid"],
        docs_val["is_valid"]
    ])

    # Step 7: Calculate Registration Status
    reg_status = calculate_registration_status(completion_pct, all_validations_passed)

    # Step 9: Generate Autofill Data
    autofill = generate_autofill(inp.profile)

    # LLM Abstract Evaluation
    abstract_review, llm_time = review_project_abstract(inp.documents.project_abstract)

    validation_details = {
        "profile": ValidationDetail(is_valid=profile_val["is_valid"], errors=profile_val["errors"]),
        "email": ValidationDetail(is_valid=email_val["is_valid"], errors=email_val["errors"]),
        "phone": ValidationDetail(is_valid=phone_val["is_valid"], errors=phone_val["errors"]),
        "team": ValidationDetail(is_valid=team_val["is_valid"], errors=team_val["errors"]),
        "documents": ValidationDetail(is_valid=docs_val["is_valid"], errors=docs_val["errors"]),
    }

    result = ProcessResultData(
        user_id=user_id,
        registration_status=reg_status,
        completion_percentage=completion_pct,
        completion_percentage_formatted=completion_pct_fmt,
        is_registration_ready=(reg_status == "Registration Ready"),
        validation_details=validation_details,
        checklist=checklist,
        autofill_data=autofill,
        project_abstract_review=abstract_review,
        llm_execution_time_seconds=llm_time
    )

    logger.info(
        f"User_id='{user_id}' processed. Status='{reg_status}', "
        f"Completion='{completion_pct_fmt}', LLM Time={llm_time}s"
    )

    return result
