import httpx
from project_mentor_agent.config import logger, OLLAMA_BASE_URL, OLLAMA_MODEL
from project_mentor_agent.models import ProcessRequest, ProcessResponse, ProjectPlanData
from project_mentor_agent.prompts import SYSTEM_PROMPT, USER_PROMPT_TEMPLATE
from project_mentor_agent.utils import parse_json_safely, CURATED_PROJECT_PLANS

# Try importing LangChain components with local direct HTTP fallbacks
try:
    from langchain_ollama import ChatOllama
    from langchain_core.messages import SystemMessage, HumanMessage
    HAS_LANGCHAIN = True
except ImportError:
    try:
        from langchain_community.chat_models import ChatOllama
        from langchain_core.messages import SystemMessage, HumanMessage
        HAS_LANGCHAIN = True
    except ImportError:
        HAS_LANGCHAIN = False

async def call_ollama(system_prompt: str, user_prompt: str) -> str:
    """
    Interfaces with Ollama using either LangChain ChatOllama wrapper or a direct HTTP request.
    """
    if HAS_LANGCHAIN:
        try:
            logger.info("Connecting to Ollama via LangChain ChatOllama...")
            llm = ChatOllama(
                base_url=OLLAMA_BASE_URL,
                model=OLLAMA_MODEL,
                format="json",
                temperature=0.2
            )
            messages = [
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_prompt)
            ]
            response = await llm.ainvoke(messages)
            return response.content
        except Exception as e:
            logger.warning(f"LangChain ChatOllama call failed: {e}. Falling back to direct HTTP...")

    logger.info("Connecting directly to Ollama endpoint via HTTP client...")
    async with httpx.AsyncClient() as client:
        payload = {
            "model": OLLAMA_MODEL,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            "stream": False,
            "format": "json",
            "options": {
                "temperature": 0.2
            }
        }
        res = await client.post(f"{OLLAMA_BASE_URL}/api/chat", json=payload, timeout=60.0)
        res.raise_for_status()
        data = res.json()
        return data["message"]["content"]

async def generate_mentor_plan(request: ProcessRequest) -> ProcessResponse:
    """
    Core business service. Triggers prompt processing and outputs valid ProcessResponse.
    """
    domain = request.input.domain
    theme = request.input.theme
    difficulty = request.input.difficulty

    logger.info(f"Received mentorship roadmap request. Domain: {domain}, Theme: {theme}, Difficulty: {difficulty}")

    user_prompt = USER_PROMPT_TEMPLATE.format(
        domain=domain,
        theme=theme,
        difficulty=difficulty
    )

    try:
        response_content = await call_ollama(SYSTEM_PROMPT, user_prompt)
        logger.info("Successfully fetched plan from Ollama.")
        parsed_dict = parse_json_safely(response_content)

        data = ProjectPlanData(
            problem_statement=parsed_dict.get("problem_statement", "N/A"),
            project_idea=parsed_dict.get("project_idea", "N/A"),
            tech_stack=parsed_dict.get("tech_stack", {}),
            datasets=parsed_dict.get("datasets", []),
            apis=parsed_dict.get("apis", []),
            architecture=parsed_dict.get("architecture", "N/A"),
            roadmap=parsed_dict.get("roadmap", []),
            presentation=parsed_dict.get("presentation", []),
            judge_preparation=parsed_dict.get("judge_preparation", []),
            ai_suggestions=parsed_dict.get("ai_suggestions", [])
        )
        return ProcessResponse(data=data)

    except Exception as e:
        logger.error(f"Failed to query Ollama backend: {e}. Falling back to local curated dataset...")
        
        # Resolve curated domain-based templates or default to coding assistant
        fallback_plan = CURATED_PROJECT_PLANS.get(domain, CURATED_PROJECT_PLANS["Default"])
        
        data = ProjectPlanData(
            problem_statement=fallback_plan["problem_statement"],
            project_idea=fallback_plan["project_idea"],
            tech_stack=fallback_plan["tech_stack"],
            datasets=fallback_plan["datasets"],
            apis=fallback_plan["apis"],
            architecture=fallback_plan["architecture"],
            roadmap=fallback_plan["roadmap"],
            presentation=fallback_plan["presentation"],
            judge_preparation=fallback_plan["judge_preparation"],
            ai_suggestions=fallback_plan["ai_suggestions"]
        )
        
        return ProcessResponse(
            status="success",
            message=f"Project plan generated successfully using fallback template due to: {str(e)}",
            data=data
        )
