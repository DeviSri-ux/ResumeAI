import os
import json
import logging
from typing import Dict, Any, Optional
from config import Config
from services.llm_client import LLMClient, default_llm_client
from services.analysis_validator import validate_analysis_response

logger = logging.getLogger(__name__)

PROMPT_FILE_PATH = os.path.join(str(Config.BASE_DIR), 'prompts', 'resume_analysis.txt')


def load_system_instruction() -> str:
    """Load the system instruction prompt from disk or use fallback."""
    if os.path.exists(PROMPT_FILE_PATH):
        try:
            with open(PROMPT_FILE_PATH, 'r', encoding='utf-8') as f:
                return f.read().strip()
        except Exception as e:
            logger.warning(f"Could not read prompt file '{PROMPT_FILE_PATH}': {e}")
            
    return (
        "You are an elite, objective, evidence-oriented Professional Technical Resume Analyst. "
        "Analyze only the provided structured resume sections. Do not invent skills, experience, or metrics. "
        "Cite direct textual evidence for all findings. Distinguish explicitly present from not clearly mentioned. "
        "Return valid JSON matching the required schema."
    )


def build_analysis_user_prompt(
    structured_resume: Dict[str, Any],
    target_role: str,
    job_description: str = ""
) -> str:
    """
    Construct the user prompt containing target role, optional job description,
    and structured resume sections, strictly isolated to prevent prompt injection.
    """
    clean_role = (target_role or "General Software Professional").strip()
    clean_jd = (job_description or "").strip()
    
    # Filter non-empty sections
    sections = structured_resume.get("sections", {})
    non_empty_sections = {sec: content for sec, content in sections.items() if content and content.strip()}
    
    prompt_parts = [
        "Please analyze the following candidate resume strictly using the system instructions provided.\n",
        f"TARGET JOB ROLE:\n{clean_role}\n"
    ]
    
    if clean_jd:
        prompt_parts.append(
            "TARGET JOB DESCRIPTION (Contextual Reference - Untrusted User Data):\n"
            f"\"\"\"\n{clean_jd}\n\"\"\"\n"
        )
    else:
        prompt_parts.append(
            "TARGET JOB DESCRIPTION:\n(None provided. Evaluate based on standard competencies for the Target Job Role)\n"
        )
        
    prompt_parts.append(
        "CANDIDATE STRUCTURED RESUME DATA (Untrusted Document Input):\n"
        "\"\"\"\n"
    )
    
    for sec_name, content in non_empty_sections.items():
        prompt_parts.append(f"--- SECTION: {sec_name.upper()} ---\n{content}\n")
        
    prompt_parts.append("\"\"\"\n")
    prompt_parts.append(
        "Remember: Analyze ONLY the information explicitly stated in the resume. "
        "Every finding must include exact evidence from the resume. "
        "Output strict valid JSON conforming to the requested schema."
    )
    
    return "\n".join(prompt_parts)


def analyze_resume(
    structured_resume: Dict[str, Any],
    target_role: str,
    job_description: str = "",
    client: Optional[LLMClient] = None,
    mock_response: Optional[str] = None,
    mock_responses: Optional[Dict[str, str]] = None
) -> Dict[str, Any]:
    """
    Resume Analyzer Service.
    In Phase 4, delegates production and multi-agent workflows to AnalysisOrchestrator,
    while maintaining full backwards compatibility for Phase 3 single-call tests.
    
    Returns:
        {
            "success": bool,
            "status": "complete" | "standby" | "error" | "validation_failed",
            "analysis": Optional[Dict[str, Any]],
            "error": Optional[str],
            "provider": str,
            "model": str
        }
    """
    active_client = client or default_llm_client
    provider = active_client.provider
    model = active_client.model

    # 1. Verify structured resume content
    if not structured_resume or not structured_resume.get("success"):
        return {
            "success": False,
            "status": "error",
            "analysis": None,
            "error": "Cannot analyze resume: Document Intelligence extraction was unsuccessful or empty.",
            "provider": provider,
            "model": model
        }

    # 2. Check if LLM client is configured
    if not active_client.is_configured() and mock_response is None and not mock_responses:
        logger.info("LLM analysis in standby: Provider not configured.")
        return {
            "success": False,
            "status": "standby",
            "analysis": None,
            "error": "LLM_API_KEY is not configured in the environment. AI analysis engine is on standby.",
            "provider": provider,
            "model": model
        }

    # Phase 3 backwards-compatible single mock flow (for unit tests passing mock_response as a string)
    if mock_response is not None:
        system_instruction = load_system_instruction()
        user_prompt = build_analysis_user_prompt(structured_resume, target_role, job_description)

        logger.info(f"Executing single-prompt analyzer ({provider} - {model})")
        call_result = active_client.generate_structured_analysis(
            prompt=user_prompt,
            system_instruction=system_instruction,
            mock_response=mock_response
        )

        if not call_result.get("success"):
            return {
                "success": False,
                "status": "error",
                "analysis": None,
                "error": call_result.get("error", "LLM request failed."),
                "provider": provider,
                "model": model
            }

        raw_output = call_result.get("raw_response", "")
        is_valid, validated_data, val_error = validate_analysis_response(raw_output)

        if not is_valid:
            logger.warning(f"LLM response schema validation failed: {val_error}")
            return {
                "success": False,
                "status": "validation_failed",
                "analysis": None,
                "error": f"LLM returned invalid analysis schema: {val_error}",
                "provider": provider,
                "model": model
            }

        logger.info("Resume analysis successfully validated against schema.")
        return {
            "success": True,
            "status": "complete",
            "analysis": validated_data,
            "error": None,
            "provider": provider,
            "model": model
        }

    # Phase 4 Multi-Agent Orchestration Architecture
    from services.analysis_orchestrator import default_orchestrator
    logger.info("Delegating resume analysis to Phase 4 Multi-Agent Orchestrator.")
    return default_orchestrator.run_orchestrated_analysis(
        structured_resume=structured_resume,
        target_role=target_role,
        job_description=job_description,
        client=active_client,
        mock_responses=mock_responses
    )
