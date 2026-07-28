import json
import logging
from typing import Any, Dict, List, Tuple
from langchain_ollama import ChatOllama
from langchain_core.messages import SystemMessage, HumanMessage

from config import settings
from models import SubmissionInput
from prompts import (
    SUBMISSION_VALIDATOR_SYSTEM_PROMPT,
    README_ANALYSIS_PROMPT,
    READINESS_SUMMARY_PROMPT,
)
from utils import (
    build_success_response,
    build_error_response,
    is_valid_url,
    check_url_reachability,
    validate_filename_and_extension,
)

logger = logging.getLogger("submission_validator_agent.service")


class SubmissionValidatorService:
    """Service handling validation of hackathon submission artifacts and readiness reporting."""

    def __init__(self):
        self.llm = None
        self._init_llm()

    def _init_llm(self):
        """Initializes the LangChain Ollama Chat model."""
        try:
            self.llm = ChatOllama(
                base_url=settings.OLLAMA_BASE_URL,
                model=settings.OLLAMA_MODEL,
                temperature=0.2,
            )
            logger.info(f"Initialized ChatOllama model '{settings.OLLAMA_MODEL}' at '{settings.OLLAMA_BASE_URL}'")
        except Exception as exc:
            logger.warning(f"Failed to initialize ChatOllama model: {exc}. Will use rule-based fallback.")
            self.llm = None

    async def validate_submission(self, sub_input: SubmissionInput) -> Dict[str, Any]:
        """Main method executing all 10 validation operations and returning structured response."""
        logger.info("Starting submission validation workflow")

        # 1. Validate required files & metadata
        required_files_res = self._validate_required_files(sub_input)

        # 2 & 6. Validate GitHub repo & visibility
        github_res = await self._validate_github_repository(sub_input)

        # 3. Validate README completeness
        readme_res = await self._validate_readme_completeness(sub_input)

        # 4. Validate documentation
        docs_res = self._validate_documentation(sub_input)

        # 5. Validate presentation duration
        presentation_res = self._validate_presentation_duration(sub_input)

        # 7. Validate links
        links_res = await self._validate_links(sub_input)

        # 8 & 9. Validate file naming conventions and sizes
        file_validations_res = self._validate_files(sub_input)

        # Combine items into structured checklist & calculate completion percentage
        checklist, completion_percentage, failures = self._calculate_checklist_and_score(
            required_files_res, github_res, readme_res, docs_res, presentation_res, links_res, file_validations_res
        )

        # 10. Generate final submission readiness report with AI summary
        ai_summary = await self._generate_ai_readiness_report(completion_percentage, checklist, failures)

        # Build clean submission status format matching requirement example
        submission_status_table = {
            "PPT": "✔" if required_files_res["details"]["ppt_present"] and file_validations_res["ppt_valid"] else "❌ Missing / Invalid",
            "Video": "✔" if required_files_res["details"]["video_present"] and presentation_res["valid"] and file_validations_res["video_valid"] else "❌ Missing / Invalid",
            "GitHub": "✔" if github_res["accessible"] and github_res["public"] else "❌ Issue Detected",
            "README": "✔" if readme_res["present"] and readme_res["is_complete"] else ("❌ Missing" if not readme_res["present"] else "❌ Incomplete"),
            "Documentation": "✔" if docs_res["documentation"] else "❌ Missing",
            "Abstract": "✔" if docs_res["abstract"] else "❌ Missing",
            "Screenshots": "✔" if docs_res["screenshots"] else "❌ Missing",
            "Demo Link": "✔" if links_res["demo_link_valid"] else "❌ Missing / Broken",
            "Presentation": "✔" if presentation_res["valid"] else "❌ Duration Exceeded",
            "Ready": f"{completion_percentage}%"
        }

        report_data = {
            "completion_percentage": completion_percentage,
            "is_ready": completion_percentage >= 90 and len(failures) == 0,
            "submission_status": submission_status_table,
            "checklist": checklist,
            "validation_details": {
                "required_files": required_files_res,
                "github_repository": github_res,
                "readme_analysis": readme_res,
                "documentation": docs_res,
                "presentation": presentation_res,
                "links": links_res,
                "files": file_validations_res,
            },
            "failures": failures,
            "ai_insights": ai_summary,
        }

        # Check for critical errors (e.g. README missing as specified in prompt example)
        if not readme_res["present"]:
            return build_error_response("README file is missing", report_data)

        logger.info(f"Submission validation completed. Readiness score: {completion_percentage}%")
        return build_success_response("Submission validation completed", report_data)

    def _validate_required_files(self, sub_input: SubmissionInput) -> Dict[str, Any]:
        """Validate presence of all required project submission artifacts."""
        has_ppt = bool(sub_input.ppt and sub_input.ppt.filename)
        has_video = bool(sub_input.video and sub_input.video.filename)
        has_github = bool(sub_input.github and sub_input.github.repository_url)
        has_docs = bool(sub_input.documentation)
        has_team = bool(sub_input.team_details)
        has_abstract = bool(sub_input.abstract)
        has_screenshots = bool(sub_input.screenshots)
        has_demo = bool(sub_input.demo_link)

        missing = []
        if not has_ppt: missing.append("PPT presentation")
        if not has_video: missing.append("Video demo")
        if not has_github: missing.append("GitHub repository")
        if not has_docs: missing.append("Documentation")
        if not has_team: missing.append("Team details")
        if not has_abstract: missing.append("Abstract")
        if not has_screenshots: missing.append("Screenshots")
        if not has_demo: missing.append("Demo link")

        return {
            "all_present": len(missing) == 0,
            "missing_files": missing,
            "details": {
                "ppt_present": has_ppt,
                "video_present": has_video,
                "github_present": has_github,
                "documentation_present": has_docs,
                "team_details_present": has_team,
                "abstract_present": has_abstract,
                "screenshots_present": has_screenshots,
                "demo_link_present": has_demo,
            }
        }

    async def _validate_github_repository(self, sub_input: SubmissionInput) -> Dict[str, Any]:
        """Validate GitHub repository existence, public visibility, and URL format."""
        if not sub_input.github or not sub_input.github.repository_url:
            return {
                "url_valid": False,
                "accessible": False,
                "public": False,
                "message": "GitHub repository URL not provided"
            }
        
        repo_url = sub_input.github.repository_url.strip()
        url_valid = is_valid_url(repo_url) and "github.com" in repo_url.lower()

        # Check public status explicitly from input or check reachability
        is_public = sub_input.github.public if sub_input.github.public is not None else True
        
        # Test URL reachability async
        reachable, reach_msg = await check_url_reachability(repo_url) if url_valid else (False, "Invalid URL structure")

        return {
            "repository_url": repo_url,
            "url_valid": url_valid,
            "accessible": reachable,
            "public": is_public and reachable,
            "reachability_message": reach_msg
        }

    async def _validate_readme_completeness(self, sub_input: SubmissionInput) -> Dict[str, Any]:
        """Validate README presence and evaluate completeness using LLM if content is available."""
        if not sub_input.github or not sub_input.github.readme_present:
            return {
                "present": False,
                "is_complete": False,
                "score": 0,
                "message": "README file is missing"
            }
        
        readme_content = sub_input.github.readme_content
        if not readme_content or not readme_content.strip():
            return {
                "present": True,
                "is_complete": True,
                "score": 75,
                "message": "README is present (content not provided for LLM deep analysis)"
            }
        
        # If content is present and LLM is initialized, analyze via LangChain ChatOllama
        if self.llm:
            try:
                formatted_prompt = README_ANALYSIS_PROMPT.format(
                    repo_url=sub_input.github.repository_url or "Unknown",
                    readme_content=readme_content[:2000]  # truncate to prevent context blowout
                )
                messages = [
                    SystemMessage(content=SUBMISSION_VALIDATOR_SYSTEM_PROMPT),
                    HumanMessage(content=formatted_prompt)
                ]
                response = await self.llm.ainvoke(messages)
                content = response.content
                
                # Parse JSON output from LLM
                try:
                    if "```json" in content:
                        content = content.split("```json")[1].split("```")[0].strip()
                    elif "```" in content:
                        content = content.split("```")[1].split("```")[0].strip()
                    analysis = json.loads(content)
                    return {
                        "present": True,
                        "is_complete": analysis.get("is_complete", True),
                        "score": analysis.get("score", 85),
                        "missing_sections": analysis.get("missing_sections", []),
                        "summary": analysis.get("summary", "README analyzed successfully")
                    }
                except Exception:
                    logger.warning("Could not parse JSON from LLM README response, fallback to default")
            except Exception as exc:
                logger.warning(f"LLM README analysis failed: {exc}")

        return {
            "present": True,
            "is_complete": True,
            "score": 80,
            "message": "README is present and verified"
        }

    def _validate_documentation(self, sub_input: SubmissionInput) -> Dict[str, Any]:
        """Validate documentation, abstract, team details, and screenshots flags."""
        return {
            "documentation": bool(sub_input.documentation),
            "abstract": bool(sub_input.abstract),
            "team_details": bool(sub_input.team_details),
            "screenshots": bool(sub_input.screenshots),
            "all_documentation_complete": bool(
                sub_input.documentation and sub_input.abstract and sub_input.team_details and sub_input.screenshots
            )
        }

    def _validate_presentation_duration(self, sub_input: SubmissionInput) -> Dict[str, Any]:
        """Validate presentation video duration against maximum limit."""
        if not sub_input.video or sub_input.video.duration_minutes is None:
            return {
                "duration_minutes": 0,
                "max_allowed_minutes": settings.MAX_PRESENTATION_DURATION,
                "valid": False,
                "message": "Video duration information missing"
            }
        
        duration = sub_input.video.duration_minutes
        max_duration = settings.MAX_PRESENTATION_DURATION
        valid = duration <= max_duration

        return {
            "duration_minutes": duration,
            "max_allowed_minutes": max_duration,
            "valid": valid,
            "message": f"Duration {duration} mins is within limit ({max_duration} mins)" if valid else f"Duration {duration} mins exceeds limit ({max_duration} mins)"
        }

    async def _validate_links(self, sub_input: SubmissionInput) -> Dict[str, Any]:
        """Validate GitHub URL and Demo link format and reachability."""
        github_url = sub_input.github.repository_url if sub_input.github else None
        demo_url = sub_input.demo_link

        gh_valid = is_valid_url(github_url)
        demo_valid = is_valid_url(demo_url)

        gh_reachable, gh_msg = await check_url_reachability(github_url) if gh_valid else (False, "Invalid URL format")
        demo_reachable, demo_msg = await check_url_reachability(demo_url) if demo_valid else (False, "Invalid URL format")

        broken_links = []
        if github_url and not gh_reachable:
            broken_links.append(f"GitHub URL ({github_url}): {gh_msg}")
        if demo_url and not demo_reachable:
            broken_links.append(f"Demo URL ({demo_url}): {demo_msg}")

        return {
            "github_link_valid": gh_valid and gh_reachable,
            "demo_link_valid": demo_valid and demo_reachable,
            "broken_links": broken_links,
            "details": {
                "github_url": github_url,
                "github_status": gh_msg,
                "demo_url": demo_url,
                "demo_status": demo_msg
            }
        }

    def _validate_files(self, sub_input: SubmissionInput) -> Dict[str, Any]:
        """Validate file size limits, formats, and naming conventions for PPT and Video."""
        # PPT validation
        ppt_valid = False
        ppt_msg = "PPT missing"
        if sub_input.ppt and sub_input.ppt.filename:
            fn_valid, fn_msg = validate_filename_and_extension(
                sub_input.ppt.filename, settings.ALLOWED_PPT_EXTENSIONS
            )
            size_valid = sub_input.ppt.size_mb is not None and sub_input.ppt.size_mb <= settings.MAX_PPT_SIZE_MB
            
            if not fn_valid:
                ppt_msg = fn_msg
            elif not size_valid:
                ppt_msg = f"Size ({sub_input.ppt.size_mb} MB) exceeds limit ({settings.MAX_PPT_SIZE_MB} MB)"
            else:
                ppt_valid = True
                ppt_msg = "PPT file format and size valid"

        # Video validation
        video_valid = False
        video_msg = "Video missing"
        if sub_input.video and sub_input.video.filename:
            fn_valid, fn_msg = validate_filename_and_extension(
                sub_input.video.filename, settings.ALLOWED_VIDEO_EXTENSIONS
            )
            size_valid = sub_input.video.size_mb is not None and sub_input.video.size_mb <= settings.MAX_VIDEO_SIZE_MB
            
            if not fn_valid:
                video_msg = fn_msg
            elif not size_valid:
                video_msg = f"Size ({sub_input.video.size_mb} MB) exceeds limit ({settings.MAX_VIDEO_SIZE_MB} MB)"
            else:
                video_valid = True
                video_msg = "Video file format and size valid"

        return {
            "ppt_valid": ppt_valid,
            "ppt_message": ppt_msg,
            "video_valid": video_valid,
            "video_message": video_msg,
            "all_files_valid": ppt_valid and video_valid
        }

    def _calculate_checklist_and_score(
        self, req_files, github_res, readme_res, docs_res, presentation_res, links_res, file_res
    ) -> Tuple[List[Dict[str, Any]], float, List[str]]:
        """Calculate score percentage and generate detailed checklist array."""
        checklist = []
        failures = []

        items = [
            ("PPT Presentation", req_files["details"]["ppt_present"] and file_res["ppt_valid"], file_res["ppt_message"]),
            ("Demo Video", req_files["details"]["video_present"] and file_res["video_valid"], file_res["video_message"]),
            ("GitHub Repository", github_res["accessible"] and github_res["public"], github_res["reachability_message"]),
            ("README File", readme_res["present"] and readme_res["is_complete"], readme_res.get("message") or readme_res.get("summary")),
            ("Documentation", docs_res["documentation"], "Documentation uploaded" if docs_res["documentation"] else "Documentation missing"),
            ("Project Abstract", docs_res["abstract"], "Abstract uploaded" if docs_res["abstract"] else "Abstract missing"),
            ("Screenshots", docs_res["screenshots"], "Screenshots uploaded" if docs_res["screenshots"] else "Screenshots missing"),
            ("Team Details", docs_res["team_details"], "Team details uploaded" if docs_res["team_details"] else "Team details missing"),
            ("Demo Link", links_res["demo_link_valid"], links_res["details"]["demo_status"]),
            ("Presentation Duration", presentation_res["valid"], presentation_res["message"]),
        ]

        passed_count = 0
        for name, ok, msg in items:
            symbol = "✔" if ok else "❌"
            status_str = "PASS" if ok else "FAIL"
            if ok:
                passed_count += 1
            else:
                failures.append(f"{name}: {msg}")

            checklist.append({
                "item": name,
                "status": status_str,
                "symbol": symbol,
                "details": msg
            })

        percentage = round((passed_count / len(items)) * 100, 1)
        return checklist, percentage, failures

    async def _generate_ai_readiness_report(
        self, score: float, checklist: List[Dict[str, Any]], failures: List[str]
    ) -> Dict[str, Any]:
        """Generate final AI recommendations and summary report using ChatOllama if available."""
        if self.llm:
            try:
                prompt_text = READINESS_SUMMARY_PROMPT.format(
                    completion_percentage=score,
                    checklist=json.dumps(checklist, indent=2),
                    failures=json.dumps(failures, indent=2)
                )
                messages = [
                    SystemMessage(content=SUBMISSION_VALIDATOR_SYSTEM_PROMPT),
                    HumanMessage(content=prompt_text)
                ]
                response = await self.llm.ainvoke(messages)
                content = response.content
                if "```json" in content:
                    content = content.split("```json")[1].split("```")[0].strip()
                elif "```" in content:
                    content = content.split("```")[1].split("```")[0].strip()
                return json.loads(content)
            except Exception as exc:
                logger.warning(f"Failed to generate AI readiness report via Ollama: {exc}")

        # Deterministic fallback summary when LLM is offline or unreachable
        status_verdict = "READY" if score >= 90 and not failures else ("NEEDS_ATTENTION" if score >= 70 else "NOT_READY")
        return {
            "status_verdict": status_verdict,
            "executive_summary": f"Submission score is {score}%. " + ("All checks passed." if not failures else f"{len(failures)} issue(s) detected."),
            "priority_actions": [f"Fix {f}" for f in failures] if failures else ["Proceed to final submission portal."],
            "recommendations": [
                "Verify repository link access from an incognito browser window.",
                "Ensure demo video link plays without permissions required."
            ]
        }
