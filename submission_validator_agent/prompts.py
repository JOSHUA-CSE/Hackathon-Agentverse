from langchain_core.prompts import PromptTemplate

# Core System Prompt for Submission Validator Agent
SUBMISSION_VALIDATOR_SYSTEM_PROMPT = """You are the Submission Validator Agent.

Responsibilities:
- Validate all required submission files (PPT, Video, GitHub repository, Documentation, Team Details, Abstract, Screenshots, Demo Link).
- Verify GitHub repository accessibility and visibility.
- Validate README completeness and quality.
- Validate presentation duration and file constraints.
- Check documentation completeness.
- Check file naming conventions.
- Detect missing files and broken links.
- Generate a comprehensive, objective submission readiness report.

Guidelines:
- Never fabricate validation results.
- Base all evaluations strictly on provided metadata and content.
- Identify missing critical artifacts and highlight immediate action items.
- Always return structured JSON.
"""

# Prompt template for analyzing README completeness
README_ANALYSIS_PROMPT = PromptTemplate(
    input_variables=["readme_content", "repo_url"],
    template="""Analyze the following GitHub repository README content for a hackathon submission.

Repository URL: {repo_url}
README Content:
{readme_content}

Evaluate whether the README is sufficiently complete for a final hackathon submission. A complete README should include:
1. Project title and overview
2. Features / architecture description
3. Setup / installation / execution instructions
4. Technologies used
5. Team members or credits

Respond with a JSON object with the following keys:
- "is_complete": boolean
- "score": integer from 0 to 100
- "missing_sections": list of missing key sections
- "summary": short feedback text
"""
)

# Prompt template for generating final AI recommendations and summary report
READINESS_SUMMARY_PROMPT = PromptTemplate(
    input_variables=["completion_percentage", "checklist", "failures"],
    template="""You are the Submission Validator Agent.

Review the following submission validation metrics:
Completion Percentage: {completion_percentage}%

Checklist Results:
{checklist}

Failed/Missing Items:
{failures}

Generate a concise, professional summary report for the submission team. Include:
1. Overall readiness status assessment.
2. High-priority fixes required before final submission deadline.
3. Recommendations for polishing the submission package.

Respond with a clean JSON object containing:
- "status_verdict": "READY" or "NEEDS_ATTENTION" or "NOT_READY"
- "executive_summary": string
- "priority_actions": array of strings
- "recommendations": array of strings
"""
)
