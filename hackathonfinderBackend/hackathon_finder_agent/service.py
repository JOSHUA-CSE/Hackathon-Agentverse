import httpx
import asyncio
import re
import json
from typing import List, Dict, Any
from hackathon_finder_agent.config import logger, OLLAMA_BASE_URL, OLLAMA_MODEL
from hackathon_finder_agent.models import UserProfile, ProcessResponse, ProcessResponseData, Recommendation
from hackathon_finder_agent.prompts import SYSTEM_PROMPT, USER_PROMPT_TEMPLATE
from hackathon_finder_agent.utils import extract_plain_text, CURATED_HACKATHONS

# Attempt imports for LangChain with fallback mechanisms
try:
    from langchain_ollama import ChatOllama
    from langchain_core.prompts import ChatPromptTemplate
    HAS_LANGCHAIN = True
except ImportError:
    try:
        from langchain_community.chat_models import ChatOllama
        from langchain_core.prompts import ChatPromptTemplate
        HAS_LANGCHAIN = True
    except ImportError:
        HAS_LANGCHAIN = False

API_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "application/json"
}

HTML_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.5"
}

async def fetch_rules_text(client: httpx.AsyncClient, url: str) -> str:
    """
    Fetches the rules page or homepage for a given hackathon and extracts its text contents.
    """
    rules_url = f"{url.rstrip('/')}/rules"
    try:
        logger.info(f"Fetching rules from: {rules_url}")
        res = await client.get(rules_url, headers=HTML_HEADERS, timeout=6.0, follow_redirects=True)
        if res.status_code == 200:
            return extract_plain_text(res.text)[:10000]  # Limit context size per hackathon
        
        # Fallback to main page if /rules does not return 200
        logger.info(f"Rules page fallback to main page for: {url}")
        res_fallback = await client.get(url, headers=HTML_HEADERS, timeout=6.0, follow_redirects=True)
        if res_fallback.status_code == 200:
            return extract_plain_text(res_fallback.text)[:10000]
    except Exception as e:
        logger.warning(f"Error fetching rules details for {url}: {e}")
    
    return "Eligibility and rules not available. Please verify on the event website."

async def get_live_devpost_hackathons(client: httpx.AsyncClient, limit: int = 5) -> List[Dict[str, Any]]:
    """
    Fetches active open hackathons from Devpost API and retrieves their rules text.
    """
    api_url = "https://devpost.com/api/hackathons"
    params = {"status[]": "open"}
    hackathons = []
    
    try:
        logger.info(f"Querying Devpost API: {api_url}")
        res = await client.get(api_url, headers=API_HEADERS, params=params, timeout=10.0)
        if res.status_code != 200:
            logger.error(f"Devpost API returned status {res.status_code}")
            return []
        
        data = res.json()
        raw_list = data.get("hackathons", [])[:limit]
        logger.info(f"Fetched {len(raw_list)} live hackathons from Devpost. Fetching rules concurrently...")
        
        # Setup concurrent rules fetching tasks
        tasks = [fetch_rules_text(client, item.get("url", "")) for item in raw_list]
        rules_texts = await asyncio.gather(*tasks)
        
        for item, rules_text in zip(raw_list, rules_texts):
            prize_html = item.get("prize_amount", "")
            # Clean HTML tags out of the prize description
            prize_clean = re.sub(r"<[^>]+>", "", prize_html).strip() if prize_html else None
            
            themes_list = item.get("themes", [])
            themes_str = ", ".join([t.get("name") for t in themes_list if t.get("name")])
            
            hackathons.append({
                "name": item.get("title", "Unknown Hackathon"),
                "theme": themes_str or "General technology",
                "description": f"Live hackathon organized by {item.get('organization_name', 'Devpost Community')}.",
                "team_size": "Individual or Team" if not item.get("invite_only") else "Invite Only",
                "registration_deadline": item.get("submission_period_dates", "See registration link"),
                "mode": "Online" if item.get("displayed_location", {}).get("location") == "Online" else "Offline",
                "prize": prize_clean,
                "registration_link": item.get("url", ""),
                "rules_text": rules_text
            })
            
    except Exception as e:
        logger.error(f"Failed to fetch live Devpost hackathons: {e}")
        
    return hackathons

def parse_llm_json(response_text: str) -> Dict[str, Any]:
    """
    Extracts and parses JSON object from LLM response string.
    """
    response_text = response_text.strip()
    try:
        return json.loads(response_text)
    except json.JSONDecodeError:
        pass
        
    # Search for JSON object block
    match = re.search(r"(\{.*})", response_text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(1))
        except json.JSONDecodeError as e:
            logger.error(f"Regex matched string but failed to parse: {e}")
            
    raise ValueError("LLM response did not contain a valid JSON object matching the requested schema.")

async def call_ollama(system_prompt: str, user_prompt: str) -> str:
    """
    Queries local Ollama using LangChain (if available) or direct HTTP client fallback.
    """
    if HAS_LANGCHAIN:
        try:
            logger.info("Interfacing with Ollama via LangChain ChatOllama...")
            llm = ChatOllama(
                base_url=OLLAMA_BASE_URL,
                model=OLLAMA_MODEL,
                format="json",
                temperature=0.0
            )
            prompt = ChatPromptTemplate.from_messages([
                ("system", system_prompt),
                ("human", user_prompt)
            ])
            chain = prompt | llm
            response = await chain.ainvoke({})
            return response.content
        except Exception as e:
            logger.warning(f"LangChain ChatOllama query failed: {e}. Falling back to direct HTTP...")
            
    # Direct HTTP Fallback
    logger.info("Querying Ollama directly via HTTP endpoints...")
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
                "temperature": 0.0
            }
        }
        res = await client.post(f"{OLLAMA_BASE_URL}/api/chat", json=payload, timeout=90.0)
        res.raise_for_status()
        data = res.json()
        return data["message"]["content"]

async def process_recommendations(profile: UserProfile) -> ProcessResponse:
    """
    Main business logic to fetch, filter, verify eligibility, and rank hackathons.
    """
    logger.info(f"Starting hackathon finder processing for user: {profile.name}")
    
    # 1. Fetch data from Devpost API
    async with httpx.AsyncClient() as client:
        live_hackathons = await get_live_devpost_hackathons(client, limit=5)
        
    # 2. Combine with curated fallback hackathons
    all_candidates = []
    
    # Add dynamic hackathons
    all_candidates.extend(live_hackathons)
    
    # Add curated hackathons (simulating Unstop, etc.)
    all_candidates.extend(CURATED_HACKATHONS)
    
    logger.info(f"Total candidate hackathons to evaluate: {len(all_candidates)}")
    
    # 3. Format hackathons for prompt representation
    hackathons_data_list = []
    for idx, h in enumerate(all_candidates, 1):
        info = (
            f"Hackathon ID: {idx}\n"
            f"Name: {h['name']}\n"
            f"Theme: {h['theme']}\n"
            f"Description: {h['description']}\n"
            f"Team Size: {h['team_size']}\n"
            f"Deadline: {h['registration_deadline']}\n"
            f"Mode: {h['mode']}\n"
            f"Prize: {h['prize'] or 'N/A'}\n"
            f"Link: {h['registration_link']}\n"
            f"Rules and Context Text:\n{h['rules_text']}\n"
            "---"
        )
        hackathons_data_list.append(info)
        
    hackathons_data_str = "\n".join(hackathons_data_list)
    
    # 4. Interpolate templates
    user_prompt = USER_PROMPT_TEMPLATE.format(
        name=profile.name,
        college=profile.college,
        year=profile.year,
        country=profile.country,
        skills=", ".join(profile.skills),
        interests=", ".join(profile.interests),
        preferred_mode=profile.preferred_mode,
        hackathons_data=hackathons_data_str
    )
    
    # 5. Invoke LLM
    try:
        response_content = await call_ollama(SYSTEM_PROMPT, user_prompt)
        logger.info("Received response from Ollama.")
        
        # 6. Parse result
        parsed_result = parse_llm_json(response_content)
        
        # 7. Convert parsed dict to matching response models
        recommendations = []
        for rec in parsed_result.get("recommendations", []):
            recommendations.append(Recommendation(
                name=rec.get("name"),
                theme=rec.get("theme"),
                description=rec.get("description"),
                team_size=rec.get("team_size"),
                registration_deadline=rec.get("registration_deadline"),
                mode=rec.get("mode"),
                prize=rec.get("prize"),
                registration_link=rec.get("registration_link"),
                eligible=rec.get("eligible", False),
                reasons=rec.get("reasons", [])
            ))
            
        data = ProcessResponseData(
            eligible=parsed_result.get("eligible", False),
            recommendations=recommendations
        )
        
        return ProcessResponse(data=data)
        
    except Exception as e:
        logger.error(f"Error processing recommendations: {e}")
        # Build graceful fallback response when LLM processing fails
        fallback_recs = []
        for idx, h in enumerate(all_candidates):
            # Simple rule-based validation fallback
            mode_match = h["mode"].lower() == profile.preferred_mode.lower()
            fallback_recs.append(Recommendation(
                name=h["name"],
                theme=h["theme"],
                description=h["description"],
                team_size=h["team_size"],
                registration_deadline=h["registration_deadline"],
                mode=h["mode"],
                prize=h["prize"],
                registration_link=h["registration_link"],
                eligible=mode_match,
                reasons=["Profile mode matched" if mode_match else "Mode mismatch (Preferred: " + profile.preferred_mode + ")"]
            ))
            
        data = ProcessResponseData(
            eligible=any(r.eligible for r in fallback_recs),
            recommendations=fallback_recs
        )
        return ProcessResponse(
            status="partial_success",
            message=f"Hackathons processed with fallback system due to: {str(e)}",
            data=data
        )
