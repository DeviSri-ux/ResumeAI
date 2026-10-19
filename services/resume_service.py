import os
import json
from datetime import datetime, timezone
from utils.validators import validate_file_upload, validate_target_role, validate_job_description, get_file_extension
from utils.helpers import format_file_size
from utils.logger import log_upload_event, log_parsing_event, scrub_secrets
from flask import current_app
from services.file_service import save_uploaded_file
from services.resume_parser import parse_resume_file
from services.resume_analyzer import analyze_resume
from services.llm_client import LLMClient
from database.db import save_submission, get_submission_by_id

def handle_resume_submission(file_storage, target_role_raw=None, job_description_raw="", user_id=None, target_role=None, job_description=""):
    """
    Validates, saves, extracts, and structures a resume submission for Phase 2 Document Intelligence,
    and dispatches to Phase 4 Multi-Agent Analyzer.
    Returns (success: bool, result_or_errors: dict).

    user_id: optional authenticated account that owns the uploaded resume. When supplied,
    the submission is stored against that account so it can be resolved later without
    ever leaking across accounts.
    """
    target_role_raw = target_role_raw if target_role_raw is not None else (target_role or "")
    job_description_raw = job_description_raw if job_description_raw is not None else (job_description or "")
    errors = {}
    
    # 1. Validate file
    is_file_valid, file_error, file_size = validate_file_upload(file_storage)
    if not is_file_valid:
        errors['file'] = file_error
        
    # 2. Validate target role
    is_role_valid, role_error, clean_role = validate_target_role(target_role_raw)
    if not is_role_valid:
        errors['role'] = role_error
        
    # 3. Validate optional job description
    is_jd_valid, jd_error, clean_jd = validate_job_description(job_description_raw)
    if not is_jd_valid:
        errors['job_description'] = jd_error
        
    if errors:
        return False, {'errors': errors}
        
    # Save file safely to disk
    original_name = file_storage.filename
    ext = get_file_extension(original_name)
    
    try:
        unique_id, safe_filename, file_path, saved_size = save_uploaded_file(file_storage)
    except Exception as e:
        safe_msg = scrub_secrets(str(e))
        return False, {'errors': {'general': f"Storage error: {safe_msg}"}}
        
    # Structured Event: Upload Received
    log_upload_event(unique_id, original_name, saved_size, ext)
    
    created_at = datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')
    
    # Phase 2: Document Intelligence pipeline (extraction, cleaning, section detection)
    parsed_resume = parse_resume_file(file_path)
    clean_text = parsed_resume.get("clean_text", "")
    parsed_json = json.dumps(parsed_resume)
    
    # Structured Event: Document Parsing
    log_parsing_event(
        submission_id=unique_id,
        success=parsed_resume.get("success", False),
        page_count=parsed_resume.get("metadata", {}).get("page_count", 0),
        word_count=parsed_resume.get("metadata", {}).get("word_count", 0),
        error=parsed_resume.get("error")
    )
    
    # Genuine Analysis Lifecycle: Record initial submission in SQLite with processing status
    initial_record = {
        'id': unique_id,
        'original_filename': original_name,
        'stored_filename': safe_filename,
        'file_path': file_path,
        'file_size': saved_size,
        'file_type': ext.upper(),
        'target_role': clean_role,
        'job_description': clean_jd,
        'status': 'uploaded_pending_analysis',
        'created_at': created_at,
        'clean_text': clean_text,
        'parsed_data': parsed_json,
        'analysis_data': '',
        'analysis_status': 'processing',
        'user_id': user_id
    }
    save_submission(initial_record)

    # Phase 4: Specialized AI Agents Resume Analyzer
    # When running under automated tests (TESTING=True) without explicit mock, keep on standby to avoid live external API calls
    is_testing = False
    try:
        if current_app and current_app.config.get('TESTING'):
            is_testing = True
    except RuntimeError:
        is_testing = False

    if is_testing:
        analysis_res = analyze_resume(parsed_resume, clean_role, clean_jd, client=LLMClient(api_key=""))
    else:
        analysis_res = analyze_resume(parsed_resume, clean_role, clean_jd)
    analysis_status = analysis_res.get("status", "standby")
    analysis_data_obj = analysis_res.get("analysis")
    failure_payload = None
    
    if not parsed_resume.get("success"):
        overall_status = "document_processing_failed"
        stored_analysis_status = "parsing_failed"
        parser_error = parsed_resume.get("error") or "Failed to extract text from document. Scanned or image-only files require readable text."
        message = f"Upload failed: {parser_error}"
        failure_payload = {
            "error": parser_error,
            "is_scanned_or_empty": parsed_resume.get("metadata", {}).get("is_scanned_or_empty", True),
            "page_count": parsed_resume.get("metadata", {}).get("page_count", 0),
            "status": "failed"
        }
        analysis_json = json.dumps(failure_payload)
    elif analysis_res.get("success"):
        overall_status = "analysis_complete"
        message = "Resume uploaded and analyzed successfully."
        analysis_json = json.dumps(analysis_data_obj) if analysis_data_obj else ""
        stored_analysis_status = analysis_status
    elif analysis_status in ("failed", "error", "validation_failed"):
        overall_status = "document_processed_analysis_failed"
        message = "Resume uploaded and parsed successfully. AI agent evaluation encountered a temporary provider error."
        err_msg = analysis_res.get("error", "AI agent evaluation encountered a temporary provider error.")

        from config import Config
        api_key = getattr(Config, 'LLM_API_KEY', '') or getattr(Config, 'HF_API_KEY', '')
        clean_err = scrub_secrets(err_msg, api_key)

        raw_agent_results = analysis_res.get("agent_results") or {}
        sanitized_agent_results = {}
        for k, v in raw_agent_results.items():
            if isinstance(v, dict):
                sanitized_agent_results[k] = {
                    "agent": v.get("agent", k),
                    "success": False,
                    "status": v.get("status", "failed"),
                    "error": scrub_secrets(str(v.get("error", "")), api_key),
                    "model": v.get("model", analysis_res.get("model", ""))
                }
            else:
                sanitized_agent_results[k] = {
                    "agent": k,
                    "success": False,
                    "status": "failed",
                    "error": scrub_secrets(str(v), api_key),
                    "model": analysis_res.get("model", "")
                }

        agent_meta = analysis_res.get("agent_metadata") or {
            "total_agents": analysis_res.get("total_agents", 5),
            "successful_count": analysis_res.get("successful_count", 0),
            "failed_count": analysis_res.get("failed_count", len(sanitized_agent_results) or 5),
            "failed_agents": analysis_res.get("failed_agents", list(sanitized_agent_results.keys())),
            "status": "failed"
        }

        agents_map = {
            "recruiter": sanitized_agent_results.get("recruiter", {}),
            "ats": sanitized_agent_results.get("ats_keyword", {}),
            "ats_keyword": sanitized_agent_results.get("ats_keyword", {}),
            "skills": sanitized_agent_results.get("skills", {}),
            "structure": sanitized_agent_results.get("structure", {}),
            "improvement": sanitized_agent_results.get("improvement", {})
        }

        failure_payload = {
            "error": clean_err,
            "provider": analysis_res.get("provider", getattr(Config, 'LLM_PROVIDER', 'unknown')),
            "model": analysis_res.get("model", getattr(Config, 'LLM_MODEL', 'unknown')),
            "agent_metadata": agent_meta,
            "agent_results": sanitized_agent_results,
            "agent_errors": analysis_res.get("agent_errors", {k: v.get("error", "") for k, v in sanitized_agent_results.items()}),
            "agents": agents_map
        }
        analysis_json = json.dumps(failure_payload)
        stored_analysis_status = analysis_status
    else:
        overall_status = "document_processed_standby"
        message = "Resume uploaded successfully. AI analysis will be available after the analysis engine is connected."
        analysis_json = ""
        stored_analysis_status = "standby"
    
    # Update SQLite record upon analysis completion
    from database.db import get_db_connection
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE submissions
            SET status = ?, analysis_data = ?, analysis_status = ?
            WHERE id = ?
        ''', (overall_status, analysis_json, stored_analysis_status, unique_id))
        conn.commit()
    except Exception:
        conn.rollback()
    finally:
        conn.close()
    
    # Auto-initialize Career Track (only when document was parsed successfully)
    if parsed_resume.get("success"):
        try:
            from services.career_track.integration import CareerTrackAdapter
            CareerTrackAdapter().initialize_career_track(unique_id)
        except Exception:
            # Isolated: ensures resume submission and analysis are never interrupted
            pass
    
    result = {
        'id': unique_id,
        'original_filename': original_name,
        'file_size': saved_size,
        'file_size_formatted': format_file_size(saved_size),
        'file_type': ext.upper(),
        'target_role': clean_role,
        'has_job_description': bool(clean_jd),
        'job_description_length': len(clean_jd),
        'created_at': created_at,
        'status': overall_status,
        'message': message,
        'parsed': parsed_resume,
        'analysis': analysis_data_obj if analysis_res.get("success") else failure_payload,
        'analysis_status': stored_analysis_status,
        'analysis_error': analysis_res.get("error"),
        'document_processing': {
            'success': parsed_resume.get('success', False),
            'sections_detected': parsed_resume.get('metadata', {}).get('sections_detected', []),
            'word_count': parsed_resume.get('metadata', {}).get('word_count', 0),
            'page_count': parsed_resume.get('metadata', {}).get('page_count', 1)
        }
    }
    
    return True, result

def get_submission(submission_id):
    """Fetch submission by ID, format display helpers, attach parsed resume and analysis objects."""
    record = get_submission_by_id(submission_id)
    if not record:
        return None
    
    record_dict = dict(record)
    record_dict['file_size_formatted'] = format_file_size(record_dict.get('file_size', 0))
    record_dict['has_job_description'] = bool(record_dict.get('job_description'))
    
    # Load parsed document data from DB or parse dynamically
    parsed = None
    if record_dict.get('parsed_data'):
        try:
            parsed = json.loads(record_dict['parsed_data'])
        except Exception:
            parsed = None
            
    if not parsed and record_dict.get('file_path') and os.path.exists(record_dict['file_path']):
        parsed = parse_resume_file(record_dict['file_path'])
        
    record_dict['parsed'] = parsed
    
    # Load analysis data from DB
    analysis = None
    analysis_error = None
    if record_dict.get('analysis_data'):
        try:
            raw_analysis = json.loads(record_dict['analysis_data'])
            if isinstance(raw_analysis, dict):
                analysis_error = raw_analysis.get('error')
                if set(raw_analysis.keys()) == {'error'}:
                    analysis = None
                else:
                    analysis = raw_analysis
            else:
                analysis = raw_analysis
        except Exception:
            analysis = None
            
    record_dict['analysis'] = analysis
    record_dict['analysis_error'] = analysis_error
    record_dict['analysis_status'] = record_dict.get('analysis_status', 'standby')
    return record_dict
