import os
from datetime import datetime
from flask import Flask, render_template, request, jsonify, redirect, url_for, flash, session
from werkzeug.exceptions import RequestEntityTooLarge
from config import Config
from database.db import init_db
from services.resume_service import handle_resume_submission, get_submission
from routes.career_routes import career_bp
from routes.study_routes import study_bp
from routes.practice_routes import practice_bp
from routes.quiz_routes import quiz_bp
from routes.search_routes import search_bp
from routes.adaptive_routes import adaptive_bp
from routes.explore_routes import explore_bp
from routes.roadmap_learning_routes import roadmap_learning_bp
from routes.multilingual_routes import multilingual_bp, get_current_learning_language
from services.multilingual.language_registry import get_supported_languages, get_language_info
from services.multilingual.translations import t

DAILY_MOTIVATIONAL_QUOTES = [
    {"quote": "Small steps every day lead to big results.", "author": "Career Focus", "tag": "Consistency"},
    {"quote": "Continuous learning is the minimum requirement for success in tech.", "author": "Brian Tracy", "tag": "Growth"},
    {"quote": "Focus on progress, not perfection. Every skill gap closed is a milestone.", "author": "Engineering Wisdom", "tag": "Milestones"},
    {"quote": "Your resume shows where you've been; your roadmap builds where you're going.", "author": "ResumeAI", "tag": "Vision"},
    {"quote": "Mastering the fundamentals turns complex problems into routine challenges.", "author": "Software Craft", "tag": "Mastery"},
    {"quote": "Targeted practice and verified evidence outweigh empty claims every time.", "author": "Tech Hiring", "tag": "Evidence"},
    {"quote": "Consistency outperforms intensity. Keep moving along your roadmap today.", "author": "Daily Drive", "tag": "Drive"}
]

# Resume readiness labels, derived strictly from the stored analysis_status.
_ANALYSIS_COMPLETE_STATES = ('complete', 'completed', 'success', 'partial')
_ANALYSIS_FAILED_STATES = ('failed', 'error', 'validation_failed')


def _as_list(value):
    """Normalise a stored field into a flat list of non-empty strings."""
    if not value:
        return []
    if isinstance(value, str):
        return [value] if value.strip() else []
    if isinstance(value, dict):
        return [str(k) for k in value.keys() if str(k).strip()]
    if isinstance(value, (list, tuple, set)):
        return [str(v) for v in value if v is not None and str(v).strip()]
    return []


def _label_list(value, *keys):
    """
    Normalise a stored field that may hold plain strings OR structured records
    (e.g. Career Track stores skills as {'name': 'Python', ...} dicts).
    Only the requested label key is extracted, so the UI never renders raw records.
    """
    if not value:
        return []
    items = [value] if isinstance(value, (str, dict)) else list(value)
    labels = []
    for item in items:
        if isinstance(item, dict):
            label = next((item.get(k) for k in keys if item.get(k)), None)
        else:
            label = item
        if label is None:
            continue
        text = str(label).strip()
        if text and text not in labels:
            labels.append(text)
    return labels


def build_resume_summary(submission, career_data):
    """
    Build a compact, honest summary of the authenticated account's own analyzed resume.

    Every field is derived from data already stored for that submission. Nothing is
    invented: a field is simply absent (empty) when the stored record does not contain it.
    """
    if not submission:
        return {"has_resume": False}

    parsed = submission.get('parsed') if isinstance(submission, dict) else None
    parsed = parsed if isinstance(parsed, dict) else {}
    analysis = submission.get('analysis') if isinstance(submission, dict) else None
    analysis = analysis if isinstance(analysis, dict) else {}

    metadata = parsed.get('metadata') if isinstance(parsed.get('metadata'), dict) else {}
    sections = parsed.get('sections') if isinstance(parsed.get('sections'), dict) else {}

    # --- Verified skills: prefer the grounded Career Track detection, then the stored
    # analysis, then the parsed document. Each source is real stored data. ---
    skill_profile = (career_data or {}).get('skill_profile') or {}
    verified_skills = _label_list(skill_profile.get('detected_skills'), 'name', 'skill_name', 'skill') \
        or _label_list(skill_profile.get('skills'), 'name', 'skill_name', 'skill')

    if not verified_skills:
        categorized = analysis.get('categorized_skills') or {}
        if isinstance(categorized, dict):
            verified_skills = (_label_list(categorized.get('technical'), 'name', 'skill_name', 'skill')
                               + _label_list(categorized.get('soft'), 'name', 'skill_name', 'skill'))
        else:
            verified_skills = _label_list(categorized, 'name', 'skill_name', 'skill')

    if not verified_skills:
        verified_skills = _label_list(parsed.get('detected_skills'), 'name', 'skill_name', 'skill') \
            or _label_list(parsed.get('skills'), 'name', 'skill_name', 'skill')

    # --- Detected sections: only sections actually found in the parsed document ---
    detected_sections = _label_list(metadata.get('sections_detected'), 'name', 'section')
    if not detected_sections:
        detected_sections = [sec for sec, body in sections.items() if str(body).strip()]

    # --- Important skill gaps: grounded gaps only, never placeholders ---
    skill_gaps = _label_list((career_data or {}).get('skill_gaps'), 'skill_name', 'name', 'skill')
    if not skill_gaps:
        jd_analysis = analysis.get('job_description_analysis') or {}
        if isinstance(jd_analysis, dict):
            skill_gaps = _label_list(jd_analysis.get('missing_skills'), 'skill_name', 'name', 'skill')

    analysis_status = (submission.get('analysis_status') or 'standby')
    sub_status = (submission.get('status') or '')
    has_skills = bool(verified_skills)
    has_profile = bool(career_data and career_data.get('career_profile'))

    if analysis_status in _ANALYSIS_COMPLETE_STATES or sub_status in ('complete', 'completed', 'analysis_complete'):
        readiness_label = "Analyzed"
        readiness_tone = "success"
        is_analyzed = True
    elif analysis_status == 'partial':
        readiness_label = "Partially Analyzed"
        readiness_tone = "warning"
        is_analyzed = True
    elif analysis_status in ('standby', 'document_processed_standby') or sub_status == 'document_processed_standby':
        if has_skills or has_profile:
            readiness_label = "Analyzed (Deterministic)"
            readiness_tone = "info"
            is_analyzed = True
        else:
            readiness_label = "Parsed — analysis pending"
            readiness_tone = "pending"
            is_analyzed = False
    elif analysis_status in _ANALYSIS_FAILED_STATES or sub_status == 'document_processed_analysis_failed':
        if has_skills or has_profile:
            readiness_label = "Deterministic Profile (AI Unavailable)"
            readiness_tone = "warning"
            is_analyzed = True
        else:
            readiness_label = "Parsed — AI analysis unavailable"
            readiness_tone = "warning"
            is_analyzed = False
    elif analysis_status in ('parsing_failed', 'failed') or sub_status == 'document_processing_failed':
        readiness_label = "Document Processing Failed"
        readiness_tone = "warning"
        is_analyzed = False
    else:
        readiness_label = "Uploaded — analysis pending"
        readiness_tone = "pending"
        is_analyzed = False

    return {
        "has_resume": True,
        "submission_id": submission.get('id'),
        "filename": submission.get('original_filename'),
        "file_type": submission.get('file_type'),
        "file_size_formatted": submission.get('file_size_formatted'),
        "target_role": submission.get('target_role'),
        "has_job_description": bool(submission.get('job_description')),
        "analysis_status": analysis_status,
        "is_analyzed": is_analyzed,
        "readiness_label": readiness_label,
        "readiness_tone": readiness_tone,
        # `created_at` is the upload timestamp. The submissions table has no
        # analyzed_at column, so it is surfaced honestly as the upload date
        # rather than being mislabelled as "Last Analyzed".
        "uploaded_at": submission.get('created_at'),
        "verified_skills": verified_skills[:8],
        "verified_skills_total": len(verified_skills),
        "detected_sections": detected_sections,
        "detected_sections_total": len(detected_sections),
        "skill_gaps": skill_gaps[:5],
        "skill_gaps_total": len(skill_gaps),
    }

def _normalize_vercel_path(wsgi_app):
    """Ensure rewritten/proxy paths never leak entrypoint filenames into Flask routing."""
    _entry_paths = {'/api/index', '/api/index.py', '/app', '/app.py'}

    def _middleware(environ, start_response):
        path = environ.get('PATH_INFO', '/') or '/'
        if path in _entry_paths or any(path.startswith(p + '/') for p in _entry_paths):
            orig = (
                environ.get('HTTP_X_VERCEL_ORIGINAL_PATH')
                or environ.get('HTTP_X_FORWARDED_URI')
                or ''
            )
            if orig and not any(orig.startswith(p) for p in _entry_paths):
                if '?' in orig:
                    orig_path, orig_qs = orig.split('?', 1)
                    if not environ.get('QUERY_STRING'):
                        environ['QUERY_STRING'] = orig_qs
                    orig = orig_path
                environ['PATH_INFO'] = orig if orig.startswith('/') else f'/{orig}'
            else:
                trimmed = path
                for p in _entry_paths:
                    if trimmed == p:
                        trimmed = '/'
                        break
                    if trimmed.startswith(p + '/'):
                        trimmed = trimmed[len(p):]
                        break
                environ['PATH_INFO'] = trimmed or '/'
            environ['SCRIPT_NAME'] = ''
        return wsgi_app(environ, start_response)

    return _middleware


def create_app(config_class=Config):
    """Application factory for ResumeAI."""
    base_dir = os.path.dirname(os.path.abspath(__file__))
    app = Flask(
        __name__,
        template_folder=os.path.join(base_dir, 'templates'),
        static_folder=os.path.join(base_dir, 'static'),
        static_url_path='/static',
    )
    app.config.from_object(config_class)

    # Ensure uploads and database folders exist
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs(os.path.dirname(app.config['DATABASE_PATH']), exist_ok=True)

    # Initialize SQLite database schema
    with app.app_context():
        init_db()
        if not app.config.get('TESTING'):
            try:
                from services.demo_service import ensure_demo_account_seeded
                ensure_demo_account_seeded()
            except Exception as demo_err:
                app.logger.warning(f"Demo account startup seed notice: {demo_err}")

    if app.config.get('IS_VERCEL'):
        from werkzeug.middleware.proxy_fix import ProxyFix
        app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1)
        app.wsgi_app = _normalize_vercel_path(app.wsgi_app)

    # Register blueprints
    app.register_blueprint(career_bp)
    app.register_blueprint(study_bp)
    app.register_blueprint(practice_bp)
    app.register_blueprint(quiz_bp)
    app.register_blueprint(search_bp)
    app.register_blueprint(adaptive_bp)
    app.register_blueprint(explore_bp)
    app.register_blueprint(roadmap_learning_bp)
    app.register_blueprint(multilingual_bp)

    @app.context_processor
    def inject_learning_language():
        return {
            "current_learning_language": {"code": "en", "name": "English", "native_name": "English", "direction": "ltr", "flag": "🇬🇧"},
            "supported_learning_languages": [{"code": "en", "name": "English", "native_name": "English", "direction": "ltr", "flag": "🇬🇧"}],
            "active_learning_language_code": "en",
            "is_authenticated": bool(session.get('user_id')),
            "current_user_name": session.get('user_name') or 'Learner',
            "current_user_email": session.get('user_email') or '',
            "current_user_role": session.get('user_role') or 'guest',
            "is_demo_user": bool(session.get('is_demo')),
            "t": lambda key, **kw: t(key, **kw),
            "translate": lambda key, **kw: t(key, **kw),
        }

    # -------------------------------------------------------------------------
    # Routes
    # -------------------------------------------------------------------------

    @app.route('/health', methods=['GET'])
    def health_check():
        """
        Public health and build identifier endpoint for ResumeAI.
        Exposes safe versioning and runtime status without leaking secrets.
        """
        from datetime import datetime, timezone
        return jsonify({
            "status": "ok",
            "application": Config.APP_NAME,
            "version": Config.VERSION,
            "build": Config.BUILD_ID,
            "environment": "development" if Config.DEBUG else "production",
            "server_time": datetime.now(timezone.utc).isoformat(),
            "features": [
                "resume_analyzer",
                "career_intelligence",
                "career_roadmap",
                "universal_study_center",
                "personalized_learning",
                "universal_practice_center",
                "universal_quiz_center",
                "adaptive_assessment",
                "universal_global_search",
                "universal_learning_engine",
                "connected_adaptive_learning",
                "adaptive_learning_intelligence",
                "universal_adaptive_engine"
            ]
        }), 200

    @app.route('/favicon.ico', methods=['GET'])
    def favicon():
        """Avoid noisy 404 errors when browsers request /favicon.ico."""
        return '', 204

    @app.route('/', methods=['GET'])
    def index():
        """Render the public product landing page.

        This is a public product introduction ('What is ResumeAI?'), deliberately
        kept separate from /dashboard, which is the user's personal workspace
        ('What is happening with my career and my learning?').
        """
        return render_template(
            'index.html',
            active_page='landing',
            is_authenticated=bool(session.get('user_id')),
        )

    @app.route('/analyze', methods=['GET'])
    def analyze_view():
        """Render the 6-pillar analysis results shell page."""
        raw_id = request.args.get('id')
        current_user_id = session.get('user_id')
        submission_id = None
        submission = None

        if current_user_id:
            from database.db import get_user_latest_submission_id, submission_belongs_to_user
            if raw_id:
                if not submission_belongs_to_user(raw_id, current_user_id):
                    return render_template(
                        'error.html',
                        error_code=403,
                        error_title="Access Denied",
                        error_message="You do not have permission to access another user's resume analysis."
                    ), 403
                submission_id = raw_id
            else:
                session_submission_id = session.get('last_submission_id')
                if session_submission_id and submission_belongs_to_user(session_submission_id, current_user_id):
                    submission_id = session_submission_id
                else:
                    submission_id = get_user_latest_submission_id(current_user_id)
        else:
            submission_id = raw_id or session.get('last_submission_id')

        if submission_id:
            submission = get_submission(submission_id)

        return render_template('report.html', submission=submission, active_page='analysis')

    @app.route('/analyzer', methods=['GET'])
    def analyzer_view():
        """Render the modern Resume Analyzer intake page."""
        raw_id = request.args.get('id')
        current_user_id = session.get('user_id')
        submission_id = None
        submission = None

        if current_user_id:
            from database.db import get_user_latest_submission_id, submission_belongs_to_user
            if raw_id:
                if not submission_belongs_to_user(raw_id, current_user_id):
                    return render_template(
                        'error.html',
                        error_code=403,
                        error_title="Access Denied",
                        error_message="You do not have permission to access another user's resume records."
                    ), 403
                submission_id = raw_id
            else:
                session_submission_id = session.get('last_submission_id')
                if session_submission_id and submission_belongs_to_user(session_submission_id, current_user_id):
                    submission_id = session_submission_id
                else:
                    submission_id = get_user_latest_submission_id(current_user_id)
        else:
            submission_id = raw_id or session.get('last_submission_id')

        if submission_id:
            submission = get_submission(submission_id)

        return render_template('analyzer.html', submission=submission, active_page='analysis')

    @app.route('/api/analysis/status/<submission_id>', methods=['GET'])
    def analysis_status_endpoint(submission_id):
        """
        User-scoped status endpoint for polling resume analysis lifecycle.
        Adheres to security invariants: User A cannot view User B's analysis status.
        """
        if not submission_id:
            return jsonify({'success': False, 'error': 'Submission ID is required.'}), 400

        from database.db import get_submission_by_id, submission_belongs_to_user

        submission = get_submission_by_id(submission_id)
        if not submission:
            return jsonify({'success': False, 'error': 'Submission not found.'}), 404

        # User isolation check (ROLE 9)
        current_user_id = session.get('user_id')
        sub_user_id = submission.get('user_id')
        last_sub_id = session.get('last_submission_id')

        # If submission belongs to an authenticated user:
        if sub_user_id:
            if not current_user_id or current_user_id != sub_user_id:
                return jsonify({'success': False, 'error': 'Access denied.'}), 403
        else:
            # Anonymous submission: only allow if matches session's last_submission_id or session has access
            if last_sub_id and last_sub_id != submission_id and not current_user_id:
                return jsonify({'success': False, 'error': 'Access denied.'}), 403

        raw_analysis_status = submission.get('analysis_status', 'standby')
        overall_status = submission.get('status', 'uploaded_pending_analysis')

        is_complete = raw_analysis_status in _ANALYSIS_COMPLETE_STATES or raw_analysis_status == 'standby'
        is_failed = raw_analysis_status in _ANALYSIS_FAILED_STATES or overall_status == 'document_processed_analysis_failed'
        is_processing = raw_analysis_status in ('processing', 'analyzing', 'queued') or (not is_complete and not is_failed)

        return jsonify({
            'success': True,
            'submission_id': submission_id,
            'status': overall_status,
            'analysis_status': raw_analysis_status,
            'is_processing': is_processing,
            'is_complete': is_complete,
            'is_failed': is_failed,
            'target_role': submission.get('target_role', ''),
            'report_url': url_for('analyze_view', id=submission_id),
            'career_url': url_for('career_dashboard_view', id=submission_id)
        }), 200

    @app.route('/dashboard', methods=['GET'])
    def dashboard_view():
        """
        Render the central Personal Dashboard.
        Consumes verified Career Track data if submission exists;
        otherwise displays structured empty states and next steps.

        For an authenticated account the submission is always resolved from that
        account's own stored resume, so one account can never surface another
        account's resume or analysis.
        """
        from database.db import get_user_latest_submission_id, submission_belongs_to_user

        raw_id = request.args.get('id')
        current_user_id = session.get('user_id')
        submission_id = None
        submission = None
        career_data = None
        todays_goal = None

        if current_user_id:
            # ---- Authenticated: resolve strictly within the signed-in account ----
            if raw_id and submission_belongs_to_user(raw_id, current_user_id):
                submission_id = raw_id
            else:
                session_submission_id = session.get('last_submission_id')
                if session_submission_id and submission_belongs_to_user(session_submission_id, current_user_id):
                    submission_id = session_submission_id
                else:
                    submission_id = get_user_latest_submission_id(current_user_id)

            if submission_id:
                submission = get_submission(submission_id)
        else:
            # ---- Anonymous: preserve the existing explicit-id / session behaviour ----
            submission_id = raw_id or session.get('last_submission_id')
            if submission_id:
                submission = get_submission(submission_id)

        if submission:
            session['last_submission_id'] = submission_id
            try:
                from services.career_track.integration import CareerTrackAdapter
                career_data = CareerTrackAdapter().initialize_career_track(submission_id)
            except Exception as err:
                app.logger.warning(f"Career Track auto-initialization error for dashboard: {err}")

        # Formulate Today's Goal from real data if available
        if career_data and career_data.get('roadmap') and career_data['roadmap'].get('stages'):
            stages = career_data['roadmap']['stages']
            current_stage_obj = None
            for s in stages:
                if s.get('status') in ['in_progress', 'not_started']:
                    current_stage_obj = s
                    break
            if not current_stage_obj and stages:
                current_stage_obj = stages[0]

            top_gap = None
            gaps = career_data.get('skill_gaps') or []
            for g in gaps:
                if g.get('priority_tier') == 'DO FIRST':
                    top_gap = g
                    break

            if top_gap:
                goal_title = f"Master {top_gap.get('skill_name')}: {current_stage_obj.get('stage_title', 'Foundation')}"
                goal_action = top_gap.get('what_to_learn') or current_stage_obj.get('what')
            else:
                goal_title = current_stage_obj.get('stage_title', 'Career Roadmap Progress')
                goal_action = current_stage_obj.get('what')

            todays_goal = {
                "title": goal_title,
                "action": goal_action,
                "stage_num": current_stage_obj.get('stage_number', 1),
                "button_text": "Start Today's Task",
                "link": f"/career/dashboard?id={submission_id}#stage-card-{current_stage_obj.get('stage_number', 1)}"
            }

        # Select daily quote deterministically based on day of year
        day_idx = datetime.now().timetuple().tm_yday % len(DAILY_MOTIVATIONAL_QUOTES)
        daily_quote = DAILY_MOTIVATIONAL_QUOTES[day_idx]

        # Calculate unread notifications count
        unread_notifs_count = 0
        if career_data and career_data.get('notifications'):
            unread_notifs_count = sum(1 for n in career_data['notifications'] if not n.get('read'))

        # Formulate Next Action from real data if available
        next_action = None
        if todays_goal:
            next_action = {
                "title": todays_goal.get('action') or todays_goal.get('title'),
                "context": f"Stage {todays_goal.get('stage_num', 1)} Objective",
                "button_text": "Continue →",
                "link": todays_goal.get('link') or f"/career/dashboard?id={submission_id}#sectionRoadmap"
            }
        elif submission:
            next_action = {
                "title": "Build Career Profile & Review Skill Gaps",
                "context": "Initial Intake",
                "button_text": "View Career Track →",
                "link": f"/career/dashboard?id={submission_id}"
            }
        else:
            next_action = {
                "title": "Start with Resume Analyzer",
                "context": "Prerequisite Step",
                "button_text": "Analyze Resume →",
                "link": "/#upload-card"
            }

        # Display name comes from the signed-in account or this account's own
        # resume. Never a hard-coded default: an authenticated user must never be
        # greeted with another identity.
        account_name = session.get('user_name')
        if account_name and account_name != 'Learner':
            user_name = account_name
        elif submission:
            parsed = submission.get('parsed') if isinstance(submission, dict) else getattr(submission, 'parsed', {})
            if isinstance(parsed, dict) and parsed.get('contact', {}).get('name'):
                user_name = parsed['contact']['name']
            else:
                user_name = 'Learner'
        else:
            user_name = 'Learner'

        # Calculate realistic progress metrics
        user_prog = career_data.get('user_progress') if career_data else {}
        roadmap_pct = user_prog.get('overall_completion_rate', 0.0) if user_prog else 0.0

        from services.study_center.study_service import get_user_learning_summary
        user_uid = session.get('user_id') or session.get('last_submission_id') or 'default_student'
        study_sum = get_user_learning_summary(user_uid)
        study_pct = study_sum.get('average_mastery', 0.0) if study_sum.get('topics_engaged', 0) > 0 else 0.0

        sub_status = submission.get('status') if isinstance(submission, dict) else getattr(submission, 'status', None)
        sub_analysis_status = submission.get('analysis_status') if isinstance(submission, dict) else getattr(submission, 'analysis_status', None)
        is_sub_analyzed = (sub_status in ('completed', 'complete', 'analysis_complete')) or (sub_analysis_status in _ANALYSIS_COMPLETE_STATES)

        # Separate, real Study / Practice / Quiz / Overall metrics (Part 7).
        # Never hard-coded, and Quiz is never copied into Practice.
        from services.study_center.study_service import get_user_channel_metrics
        channel_metrics = get_user_channel_metrics(user_uid)

        progress_snapshot = {
            "resume_analysis": 100 if is_sub_analyzed else (75 if (career_data and career_data.get('career_profile')) else 0),
            "career_intelligence": 100 if (career_data and career_data.get('career_profile')) else 0,
            "roadmap_completion": roadmap_pct,
            "study_understanding": channel_metrics['study_understanding'],
            "practice_performance": channel_metrics['practice_performance'],
            "quiz_score": channel_metrics['quiz_score'],
            "overall_progress": channel_metrics['overall_progress'],
            "topics_engaged": channel_metrics['topics_engaged'],
        }

        from services.study_center.daily_focus_engine import compute_daily_learning_focus
        daily_focus = compute_daily_learning_focus(user_uid, submission_id)

        from services.adaptive_learning import get_adaptive_state
        adaptive_state = get_adaptive_state(user_uid, submission_id)
        adaptive_next = adaptive_state.get('recommended_action')

        if adaptive_next:
            next_action = {
                "title": f"{adaptive_next.get('action_type')}: {adaptive_next.get('topic_title')}",
                "context": adaptive_next.get('reason'),
                "button_text": adaptive_next.get('button_label', 'Continue →'),
                "link": adaptive_next.get('target_url', '#'),
                "priority_score": adaptive_next.get('priority_score', 0.8),
                "urgency": adaptive_next.get('urgency', 'MEDIUM'),
                "action_type": adaptive_next.get('action_type', 'STUDY'),
                "topic_title": adaptive_next.get('topic_title'),
                "concept_name": adaptive_next.get('concept_name')
            }

        # Load real gamification state (XP, streak, badges, avatars, 3 daily goals)
        gamification = {}
        try:
            from services.gamification_service import get_full_dashboard_gamification
            gamification = get_full_dashboard_gamification(user_uid, submission_id)
        except Exception as gam_err:
            app.logger.warning(f"Gamification service error: {gam_err}")
            gamification = {
                "streak_days": 0,
                "total_xp": 0,
                "badges": [],
                "badges_count": 0,
                "avatars": [],
                "unlocked_avatars_count": 0,
                "total_avatars_count": 6,
                "primary_avatar": {"icon": "🎓", "name": "Starter Scholar"},
                "daily_goals": {}
            }

        # Real-data summary of this account's own analyzed resume (never invented content)
        resume_summary = build_resume_summary(submission, career_data)

        return render_template(
            'personal_dashboard.html',
            submission=submission,
            resume_summary=resume_summary,
            is_authenticated=bool(current_user_id),
            career_data=career_data,
            todays_goal=todays_goal,
            daily_focus=daily_focus,
            adaptive_state=adaptive_state,
            next_action=next_action,
            user_name=user_name,
            daily_quote=daily_quote,
            unread_notifs_count=unread_notifs_count,
            progress_snapshot=progress_snapshot,
            gamification=gamification,
            active_page='dashboard'
        )

    @app.route('/career/dashboard', methods=['GET'])
    def career_dashboard_view():
        """Render the Career Intelligence dashboard page."""
        raw_id = request.args.get('id')
        current_user_id = session.get('user_id')
        submission_id = None
        submission = None
        not_found = False
        career_data = None

        if current_user_id:
            from database.db import get_user_latest_submission_id, submission_belongs_to_user
            if raw_id:
                if not submission_belongs_to_user(raw_id, current_user_id):
                    return render_template(
                        'error.html',
                        error_code=403,
                        error_title="Access Denied",
                        error_message="You do not have permission to access another user's career records."
                    ), 403
                submission_id = raw_id
            else:
                session_submission_id = session.get('last_submission_id')
                if session_submission_id and submission_belongs_to_user(session_submission_id, current_user_id):
                    submission_id = session_submission_id
                else:
                    submission_id = get_user_latest_submission_id(current_user_id)
        else:
            submission_id = raw_id or session.get('last_submission_id')

        if submission_id:
            submission = get_submission(submission_id)
            if not submission:
                if raw_id:
                    not_found = True
            else:
                session['last_submission_id'] = submission_id
                # Ensure Career Track is initialized
                try:
                    from services.career_track.integration import CareerTrackAdapter
                    career_data = CareerTrackAdapter().initialize_career_track(submission_id)
                except Exception as err:
                    app.logger.warning("Could not initialize career track: %s", err)

        user_uid = session.get('user_id') or session.get('last_submission_id') or 'default_student'
        from services.adaptive_learning import get_adaptive_state
        adaptive_state = get_adaptive_state(user_uid, submission_id)

        role_benchmark = None
        if submission:
            target_role = submission.get('target_role') if isinstance(submission, dict) else getattr(submission, 'target_role', None)
            if target_role:
                from services.career_track.role_benchmarks import get_role_benchmark
                role_benchmark = get_role_benchmark(target_role)

        return render_template(
            'career_dashboard.html',
            submission=submission,
            career_data=career_data,
            adaptive_state=adaptive_state,
            role_benchmark=role_benchmark,
            not_found=not_found,
            active_page='career'
        )

    @app.route('/roadmap', methods=['GET'])
    def roadmap_view():
        """Render the dedicated Career Roadmap page, answering 'What should I do next?'"""
        raw_id = request.args.get('id')
        current_user_id = session.get('user_id')
        submission_id = None
        submission = None
        not_found = False
        career_data = None

        if current_user_id:
            from database.db import get_user_latest_submission_id, submission_belongs_to_user
            if raw_id:
                sub_check = get_submission(raw_id)
                if sub_check and sub_check.get('user_id') and sub_check.get('user_id') != current_user_id:
                    return render_template(
                        'error.html',
                        error_code=403,
                        error_title="Access Denied",
                        error_message="You do not have permission to access another user's career roadmap."
                    ), 403
                submission_id = raw_id
            else:
                session_submission_id = session.get('last_submission_id')
                if session_submission_id and submission_belongs_to_user(session_submission_id, current_user_id):
                    submission_id = session_submission_id
                else:
                    submission_id = get_user_latest_submission_id(current_user_id)
        else:
            submission_id = raw_id or session.get('last_submission_id')

        if submission_id:
            submission = get_submission(submission_id)
            if not submission:
                if raw_id:
                    not_found = True
            else:
                session['last_submission_id'] = submission_id
                try:
                    from services.career_track.integration import CareerTrackAdapter
                    career_data = CareerTrackAdapter().initialize_career_track(submission_id)
                except Exception as err:
                    app.logger.warning("Could not initialize career track for roadmap: %s", err)

        user_uid = session.get('user_id') or session.get('last_submission_id') or 'default_student'
        from services.adaptive_learning import get_adaptive_state
        adaptive_state = get_adaptive_state(user_uid, submission_id)

        from services.adaptive_learning.evidence_engine import CANONICAL_TOPICS_CATALOG
        from services.learning_progress import (
            get_roadmap_progress,
            sync_roadmap_stage_status,
        )

        # Canonical stage status comes from the shared learning-progress layer.
        # sync_roadmap_stage_status is idempotent and evidence-based: it writes
        # roadmap_items.status/current_stage so every consumer sees real progress
        # instead of the generation-time placeholder.
        shared_progress = {'current_stage': None, 'total_stages': 0, 'stages': []}
        if submission and submission_id:
            try:
                shared_progress = sync_roadmap_stage_status(user_uid, submission_id)
            except Exception as err:  # never block the page on progress sync
                app.logger.warning("Shared progress sync failed for roadmap: %s", err)
                try:
                    shared_progress = get_roadmap_progress(user_uid, submission_id)
                except Exception:
                    shared_progress = {'current_stage': None, 'total_stages': 0, 'stages': []}

        from database.roadmap_hierarchy_db import get_roadmap_hierarchy
        hierarchy = get_roadmap_hierarchy(submission_id) if submission_id else []

        return render_template(
            'roadmap.html',
            submission=submission,
            career_data=career_data,
            adaptive_state=adaptive_state,
            canonical_catalog=CANONICAL_TOPICS_CATALOG,
            shared_progress=shared_progress,
            hierarchy=hierarchy,
            not_found=not_found,
            active_page='roadmap'
        )

    @app.route('/api/<any(study,practice,quiz):center>/subtopics/<subtopic_id>', methods=['GET'])
    def api_subtopic_identity(center, subtopic_id):
        topic_id = request.args.get('topic_id')
        if not topic_id:
            return jsonify({'success': False, 'error': 'Missing topic_id'}), 400
        from services.learning_identity import resolve_learning_identity
        identity = resolve_learning_identity(topic_id, subtopic_id)
        if not identity.get('resolved') or identity.get('subtopic_id') != subtopic_id:
            return jsonify({'success': False, 'error': 'Subtopic not resolved for topic'}), 404
        return jsonify({'success': True, 'subtopic': identity})

    @app.route('/career/set-target-role', methods=['POST'])
    def set_target_role():
        """
        Dynamically update target role for candidate, recalculating role benchmarks,
        skill gaps, and 7-stage roadmap while strictly preserving prior learning history.
        """
        data = request.get_json(silent=True) or request.form
        submission_id = data.get('submission_id') or session.get('last_submission_id')
        new_role = (data.get('target_role') or '').strip()

        if not submission_id or not new_role:
            if request.is_json:
                return jsonify({"success": False, "error": "Missing submission ID or target role."}), 400
            flash("Please provide a valid target role.", "error")
            return redirect(url_for('roadmap_view', id=submission_id))

        current_user_id = session.get('user_id')
        if current_user_id:
            from database.db import submission_belongs_to_user
            if not submission_belongs_to_user(submission_id, current_user_id):
                if request.is_json:
                    return jsonify({"success": False, "error": "Access denied."}), 403
                flash("You do not have permission to update another user's roadmap.", "error")
                return redirect(url_for('dashboard_view'))

        from database.db import get_db_connection
        conn = get_db_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("UPDATE submissions SET target_role = ? WHERE id = ?", (new_role, submission_id))
            conn.commit()
        finally:
            conn.close()

        # Recalculate Career Track with new target role
        try:
            from services.career_track.integration import CareerTrackAdapter
            CareerTrackAdapter().initialize_career_track(submission_id)
        except Exception as err:
            app.logger.warning("Could not re-initialize career track on target role change: %s", err)

        if request.is_json:
            return jsonify({
                "success": True,
                "message": f"Target role updated to {new_role}.",
                "target_role": new_role,
                "redirect_url": url_for('roadmap_view', id=submission_id)
            }), 200

        flash(f"Target role updated to {new_role}. Your roadmap has been recalculated.", "success")
        return redirect(url_for('roadmap_view', id=submission_id))

    @app.route('/profile', methods=['GET'])
    @app.route('/achievements', methods=['GET'])
    def profile_view():
        """Render user profile, active avatar selection, and verified achievements collection."""
        current_user_id = session.get('user_id')
        user_name = session.get('user_name') or 'Learner'
        user_email = session.get('user_email')

        if current_user_id:
            from database.auth_db import get_user_by_id
            user_data = get_user_by_id(current_user_id)
            if user_data:
                if user_data.get('name'):
                    user_name = user_data['name']
                user_email = user_data.get('email')

        submission_id = session.get('last_submission_id')
        user_uid = current_user_id or submission_id or 'default_student'

        from services.gamification_service import get_full_dashboard_gamification
        gamification = get_full_dashboard_gamification(user_uid, submission_id)

        target_role = None
        submission = None
        if submission_id:
            submission = get_submission(submission_id)
            if submission:
                target_role = submission.get('target_role') if isinstance(submission, dict) else getattr(submission, 'target_role', None)

        return render_template(
            'profile_achievements.html',
            user_name=user_name,
            user_email=user_email,
            target_role=target_role,
            gamification=gamification,
            primary_avatar=gamification.get('primary_avatar'),
            submission=submission,
            active_page='profile'
        )

    @app.route('/api/profile/update', methods=['POST'])
    def api_update_profile():
        """Update display name and/or active avatar for the current user."""
        current_user_id = session.get('user_id')
        data = request.get_json(silent=True) or request.form
        new_name = (data.get('name') or '').strip()
        new_avatar_id = (data.get('avatar_id') or '').strip()

        if new_name:
            session['user_name'] = new_name
        if new_avatar_id:
            session['avatar_id'] = new_avatar_id

        if current_user_id:
            from database.auth_db import update_user_profile
            update_user_profile(current_user_id, name=new_name or None, avatar_id=new_avatar_id or None)

        return jsonify({
            'success': True,
            'name': session.get('user_name') or 'Learner',
            'avatar_id': session.get('avatar_id') or 'starter_scholar'
        })

    @app.route('/improvements', methods=['GET'])
    def improvements_view():
        """Render dedicated Evidence Improvements & Growth Delta view."""
        current_user_id = session.get('user_id')
        raw_id = request.args.get('id')
        submission_id = raw_id or session.get('last_submission_id')
        submission = get_submission(submission_id) if submission_id else None
        user_uid = current_user_id or submission_id or 'default_student'

        from services.adaptive_learning import get_adaptive_state
        adaptive_state = get_adaptive_state(user_uid, submission_id)

        from database.career_db import get_skill_gaps, get_career_profile
        gaps = get_skill_gaps(submission_id) if submission_id else []

        from services.study_center.study_service import get_user_channel_metrics, get_user_learning_summary
        metrics = get_user_channel_metrics(user_uid)
        study_sum = get_user_learning_summary(user_uid)

        improvements_list = []
        if study_sum.get('completed_count', 0) > 0:
            improvements_list.append({
                'title': f"Completed {study_sum['completed_count']} In-Depth Study Modules",
                'delta_label': f"+{int(metrics.get('study_understanding', 0))}% Mastery",
                'description': "Demonstrated conceptual understanding across curriculum milestones through reading and self-check evaluations.",
                'evidence_source': 'Study Center Records',
                'timestamp': 'Recent'
            })

        if metrics.get('practice_performance', 0) > 0:
            improvements_list.append({
                'title': 'Practical Application & Coding Fluency',
                'delta_label': f"{int(metrics['practice_performance'])}% Accuracy",
                'description': 'Solved practical exercises with validated test cases and syntax checks.',
                'evidence_source': 'Practice Center Submissions',
                'timestamp': 'Recent'
            })

        if metrics.get('quiz_score', 0) > 0:
            improvements_list.append({
                'title': 'Diagnostic Quiz Mastery',
                'delta_label': f"{int(metrics['quiz_score'])}% Score",
                'description': 'Verified retention and application against time-bound diagnostic assessments.',
                'evidence_source': 'Quiz Diagnostic Assessment',
                'timestamp': 'Recent'
            })

        next_recommendations = []
        if adaptive_state and adaptive_state.get('recommended_action'):
            rec = adaptive_state['recommended_action']
            next_recommendations.append({
                'title': rec.get('topic_title'),
                'category': rec.get('action_type', 'NEXT STEP'),
                'reason': rec.get('reason'),
                'url': rec.get('target_url', '#'),
                'button_label': rec.get('button_label', 'Improve Now →')
            })

        for g in gaps[:3]:
            if getattr(g, 'priority_tier', '') == 'DO FIRST':
                next_recommendations.append({
                    'title': f"Address Gap: {g.skill_name}",
                    'category': 'DO FIRST',
                    'reason': getattr(g, 'why_it_matters', '') or f"Critical requirement for {submission.target_role if submission else 'target role'}.",
                    'url': url_for('roadmap_view', id=submission_id or ''),
                    'button_label': 'View in Roadmap →'
                })

        verified_skills_count = len(adaptive_state.get('verified_skills', [])) if adaptive_state else 0
        if not verified_skills_count and submission and getattr(submission, 'detected_skills', None):
            verified_skills_count = len(submission.detected_skills)

        return render_template(
            'improvements.html',
            submission=submission,
            user_name=session.get('user_name') or 'Learner',
            verified_skills_count=verified_skills_count,
            addressed_gaps_count=sum(1 for g in gaps if getattr(g, 'priority_tier', '') == 'DO FIRST'),
            completed_milestones_count=study_sum.get('completed_count', 0),
            accuracy_delta=None,
            improvements_list=improvements_list,
            next_recommendations=next_recommendations,
            active_page='improvements'
        )

    @app.route('/progress', methods=['GET'])
    def progress_view():
        """Render dedicated Learning Journey Progress view."""
        current_user_id = session.get('user_id')
        raw_id = request.args.get('id')
        submission_id = raw_id or session.get('last_submission_id')
        submission = get_submission(submission_id) if submission_id else None
        user_uid = current_user_id or submission_id or 'default_student'

        from services.learning_progress import get_roadmap_progress
        from services.study_center.study_service import get_user_channel_metrics, get_user_learning_summary
        from services.practice_center.practice_service import get_practice_home_data
        from database.quiz_db import get_user_quiz_history
        from database.career_db import get_roadmap

        channel_metrics = get_user_channel_metrics(user_uid)
        study_sum = get_user_learning_summary(user_uid)
        practice_data = get_practice_home_data(user_uid, submission_id)
        quiz_history = get_user_quiz_history(user_uid, limit=10)
        roadmap_progress = get_roadmap_progress(user_uid, submission_id)

        roadmap_items = []
        roadmap = get_roadmap(submission_id) if submission_id else None
        if roadmap and getattr(roadmap, 'items', None):
            roadmap_items = roadmap.items

        activity_logs = []
        for q in quiz_history:
            activity_logs.append({
                'activity_type': 'quiz',
                'title': f"Quiz Assessment: {q.get('topic_title', 'Diagnostic')}",
                'xp_earned': 30 if q.get('score', 0) >= 70 else 15,
                'created_at': q.get('completed_at') or q.get('started_at')
            })
        for s in practice_data.get('recent_sessions', []):
            activity_logs.append({
                'activity_type': 'practice',
                'title': f"Practice Session: {s.get('topic_title', 'Exercise')}",
                'xp_earned': s.get('xp_earned', 20),
                'created_at': s.get('created_at', 'Recent')
            })

        return render_template(
            'progress.html',
            submission=submission,
            user_name=session.get('user_name') or 'Learner',
            channel_metrics=channel_metrics,
            study_summary=study_sum,
            practice_stats=practice_data.get('daily_summary', {}),
            quiz_summary={'total_sessions': len(quiz_history)},
            roadmap_progress=roadmap_progress,
            roadmap_items=roadmap_items,
            completed_objectives_count=sum(1 for s in roadmap_progress.get('stages', []) if s.get('status') == 'completed'),
            total_objectives_count=len(roadmap_progress.get('stages', [])) or len(roadmap_items),
            activity_logs=activity_logs,
            active_page='progress'
        )

    @app.route('/login', methods=['GET'])
    def login_page():
        """Render dedicated Sign In & Demo Login page."""
        return render_template('auth/login.html', active_page='login')

    @app.route('/signup', methods=['GET'])
    def signup_page():
        """Render dedicated Create Account page."""
        return render_template('auth/signup.html', active_page='signup')

    @app.route('/privacy', methods=['GET'])
    def privacy_page():
        """Render Privacy Policy information page."""
        return render_template(
            'legal/info.html',
            page_title='Privacy Policy',
            page_badge='Data & Privacy',
            page_subtitle='How ResumeAI handles uploaded resumes, account data, and session security.',
            sections=[
                {
                    'heading': 'Resume & Document Isolation',
                    'body': 'Uploaded PDF and DOCX resumes are parsed to extract structured skills and career roadmap milestones. Authenticated accounts are strictly isolated so no account can view or modify another user\'s resume records.'
                },
                {
                    'heading': 'Demo Account Separation',
                    'body': 'The built-in Demo Account uses pre-seeded sample career data and runs in an isolated demo role separate from personal user accounts.'
                },
                {
                    'heading': 'Credential & API Key Protection',
                    'body': 'Passwords are stored using cryptographic salted hashes (Werkzeug PBKDF2/scrypt). Third-party AI provider tokens are kept strictly server-side and automatically redacted from logs.'
                },
            ],
            active_page='landing'
        )

    @app.route('/terms', methods=['GET'])
    def terms_page():
        """Render Terms of Service information page."""
        return render_template(
            'legal/info.html',
            page_title='Terms of Service',
            page_badge='Platform Guidelines',
            page_subtitle='Intended usage and evidence-based evaluation principles for ResumeAI.',
            sections=[
                {
                    'heading': 'Evidence-Grounded Analysis',
                    'body': 'ResumeAI evaluates your uploaded resume strictly against stated content and industry role benchmarks. Recommendations are advisory career guidance tools.'
                },
                {
                    'heading': 'Acceptable Use',
                    'body': 'Only upload documents you have the right to analyze. Automated scraping, unauthorized access attempts across accounts, or uploading non-resume executables is prohibited.'
                },
                {
                    'heading': 'Serverless & Demo Environment Notice',
                    'body': 'On demonstration deployments, temporary uploaded files and demo session changes may reset between serverless cold starts, while the seeded demo workspace remains available.'
                },
            ],
            active_page='landing'
        )

    @app.route('/help', methods=['GET'])
    def help_page():
        """Render Help & Quick Start Guide page."""
        return render_template(
            'legal/info.html',
            page_title='Help & Quick Start',
            page_badge='Support Center',
            page_subtitle='Get the most out of ResumeAI in four guided steps.',
            sections=[
                {
                    'heading': '1. Try the Demo or Sign In',
                    'body': 'Click "Try Demo Account" from the Login page or account modal to explore a pre-populated Full Stack Developer workspace, or create your own free account.'
                },
                {
                    'heading': '2. Upload Your Resume (PDF or DOCX)',
                    'body': 'Open Resume Analyzer, select a PDF or DOCX file (up to 10 MB), choose your target role, and optionally paste a job description for requirement matching.'
                },
                {
                    'heading': '3. Follow Your Career Roadmap',
                    'body': 'Review your verified skills and prioritized skill gaps in Career Intelligence, then step through Study Center, Practice Center, and Quiz Center in roadmap order.'
                },
            ],
            active_page='help'
        )

    @app.route('/auth/signup', methods=['POST'])
    @app.route('/auth/register', methods=['POST'])
    def auth_signup():
        """Handle real user account registration with proper validation."""
        is_ajax = request.headers.get('X-Requested-With') == 'XMLHttpRequest' or \
                  'application/json' in request.headers.get('Accept', '') or \
                  request.is_json
        data = request.get_json(silent=True) if request.is_json else request.form

        email = (data.get('email') or '').strip().lower()
        password = (data.get('password') or '').strip()
        name = (data.get('name') or '').strip()

        if not email or '@' not in email or '.' not in email.split('@')[-1]:
            msg = "Please provide a valid email address."
            if is_ajax:
                return jsonify({'success': False, 'message': msg}), 400
            flash(msg, 'error')
            return redirect(url_for('signup_page'))

        if not password or len(password) < 6:
            msg = "Password must be at least 6 characters long."
            if is_ajax:
                return jsonify({'success': False, 'message': msg}), 400
            flash(msg, 'error')
            return redirect(url_for('signup_page'))

        from database.auth_db import get_user_by_email, create_user
        existing = get_user_by_email(email)
        if existing:
            msg = "An account with this email already exists. Please log in instead."
            if is_ajax:
                return jsonify({'success': False, 'message': msg}), 409
            flash(msg, 'error')
            return redirect(url_for('login_page'))

        user = create_user(email, password, name or email.split('@')[0].capitalize(), role='user', is_demo=False)

        # Establish session
        session['user_id'] = user['id']
        session['user_email'] = user['email']
        session['user_name'] = user['name']
        session['user_role'] = user.get('role', 'user')
        session['is_demo'] = False
        session['avatar_id'] = user.get('avatar_id', 'starter_scholar')

        # Carry forward guest learning language to newly created user
        guest_lang = session.get('learning_language')
        if guest_lang and guest_lang != 'en':
            from database.auth_db import update_user_learning_language
            try:
                update_user_learning_language(user['id'], guest_lang)
            except Exception:
                pass

        # Restore the session to this account's own latest resume (never another account's)
        from database.db import get_user_latest_submission_id
        own_submission_id = get_user_latest_submission_id(user['id'])
        if own_submission_id:
            session['last_submission_id'] = own_submission_id
        else:
            session.pop('last_submission_id', None)

        success_msg = "Account created successfully. Welcome to ResumeAI."
        if is_ajax:
            return jsonify({
                'success': True,
                'message': success_msg,
                'user': {
                    "id": user['id'],
                    "email": user['email'],
                    "name": user['name'],
                    "role": user.get('role', 'user'),
                    "is_demo": False,
                },
                'redirect_url': url_for('dashboard_view')
            }), 200
        flash(success_msg, 'success')
        return redirect(url_for('dashboard_view'))

    @app.route('/auth/login', methods=['POST'])
    def auth_login():
        """Handle user login with strict credential verification and session restoration."""
        is_ajax = request.headers.get('X-Requested-With') == 'XMLHttpRequest' or \
                  'application/json' in request.headers.get('Accept', '') or \
                  request.is_json
        data = request.get_json(silent=True) if request.is_json else request.form

        email = (data.get('email') or '').strip().lower()
        password = (data.get('password') or '').strip()

        if not email or not password:
            msg = "Both email and password are required."
            if is_ajax:
                return jsonify({'success': False, 'message': msg}), 400
            flash(msg, 'error')
            return redirect(url_for('login_page'))

        from database.auth_db import verify_user_credentials
        user = verify_user_credentials(email, password)
        if not user:
            msg = "Invalid email or password. Please check your credentials or try the Demo Account."
            if is_ajax:
                return jsonify({'success': False, 'message': msg}), 401
            flash(msg, 'error')
            return redirect(url_for('login_page'))

        # Establish session
        session['user_id'] = user['id']
        session['user_email'] = user['email']
        session['user_name'] = user['name']
        session['user_role'] = user.get('role', 'user')
        session['is_demo'] = bool(user.get('is_demo'))
        session['avatar_id'] = user.get('avatar_id', 'starter_scholar')

        # Restore or carry forward learning language preference
        from database.auth_db import update_user_learning_language
        guest_lang = session.get('learning_language')
        user_lang = user.get('learning_language')
        if user_lang and user_lang != 'en':
            session['learning_language'] = user_lang
        elif guest_lang and guest_lang != 'en':
            session['learning_language'] = guest_lang
            try:
                update_user_learning_language(user['id'], guest_lang)
            except Exception:
                pass
        elif user_lang:
            session['learning_language'] = user_lang

        # Restore the session to this account's own latest resume (never another account's)
        from database.db import get_user_latest_submission_id
        own_submission_id = get_user_latest_submission_id(user['id'])
        if own_submission_id:
            session['last_submission_id'] = own_submission_id
        else:
            session.pop('last_submission_id', None)

        success_msg = f"Welcome back, {user['name']}!"
        if is_ajax:
            return jsonify({
                'success': True,
                'message': success_msg,
                'user': {
                    "id": user['id'],
                    "email": user['email'],
                    "name": user['name'],
                    "role": user.get('role', 'user'),
                    "is_demo": bool(user.get('is_demo')),
                },
                'redirect_url': url_for('dashboard_view')
            }), 200
        flash(success_msg, 'success')
        return redirect(url_for('dashboard_view'))

    @app.route('/auth/demo', methods=['POST'])
    def auth_demo():
        """
        Sign in as the pre-seeded, non-privileged Demo Account.
        Ensures demo data exists even on fresh serverless cold starts,
        verifies credentials server-side, and isolates demo data from real users.
        """
        is_ajax = request.headers.get('X-Requested-With') == 'XMLHttpRequest' or \
                  'application/json' in request.headers.get('Accept', '') or \
                  request.is_json

        try:
            from services.demo_service import authenticate_demo_user
            from database.db import get_user_latest_submission_id
            user = authenticate_demo_user()
        except Exception as err:
            app.logger.error("Demo authentication error: %s", err)
            msg = "Unable to start demo session right now. Please try again."
            if is_ajax:
                return jsonify({'success': False, 'message': msg}), 500
            flash(msg, 'error')
            return redirect(url_for('login_page'))

        session['user_id'] = user['id']
        session['user_email'] = user['email']
        session['user_name'] = user['name']
        session['user_role'] = user.get('role', 'demo')
        session['is_demo'] = True
        session['avatar_id'] = user.get('avatar_id', 'career_architect')

        own_submission_id = get_user_latest_submission_id(user['id'])
        if own_submission_id:
            session['last_submission_id'] = own_submission_id
        else:
            session.pop('last_submission_id', None)

        success_msg = f"Signed in to Demo Workspace as {user['name']}."
        if is_ajax:
            return jsonify({
                'success': True,
                'message': success_msg,
                'user': {
                    "id": user['id'],
                    "email": user['email'],
                    "name": user['name'],
                    "role": user.get('role', 'demo'),
                    "is_demo": True,
                },
                'redirect_url': url_for('dashboard_view')
            }), 200
        flash(success_msg, 'success')
        return redirect(url_for('dashboard_view'))

    @app.route('/auth/logout', methods=['GET', 'POST'])
    def auth_logout():
        """Log out the current user by clearing session identity."""
        is_ajax = request.headers.get('X-Requested-With') == 'XMLHttpRequest' or \
                  'application/json' in request.headers.get('Accept', '') or \
                  request.is_json
        session.pop('user_id', None)
        session.pop('user_email', None)
        session.pop('user_name', None)
        session.pop('user_role', None)
        session.pop('is_demo', None)
        session.pop('avatar_id', None)
        session.pop('last_submission_id', None)
        msg = "You have been safely signed out."
        if is_ajax:
            return jsonify({'success': True, 'message': msg, 'redirect_url': url_for('index')}), 200
        flash(msg, "info")
        return redirect(url_for('index'))

    @app.route('/analyze', methods=['POST'])
    def analyze_submit():
        """
        Handle resume file upload, role validation, and intake processing.
        Does NOT execute or simulate fake AI analysis (Phase 1 Foundation).
        """
        is_ajax = request.headers.get('X-Requested-With') == 'XMLHttpRequest' or \
                  'application/json' in request.headers.get('Accept', '')

        # 1. Retrieve form fields
        file_obj = request.files.get('resume_file')
        target_role = request.form.get('target_role', '')
        job_description = request.form.get('job_description', '')

        # 2. Process via resume service
        # Tie the stored resume to the authenticated account (when signed in) so the
        # dashboard can resolve this account's own resume without cross-account leakage.
        success, result_data = handle_resume_submission(
            file_obj, target_role, job_description,
            user_id=session.get('user_id')
        )

        if not success:
            errors = result_data.get('errors', {})
            if is_ajax:
                return jsonify({
                    'success': False,
                    'message': 'Validation failed. Please correct the highlighted errors.',
                    'errors': errors
                }), 400
            
            # Standard form submission fallback
            for field, err in errors.items():
                flash(f"{field.capitalize()}: {err}", 'error')
            return redirect(url_for('index') + '#upload-card')

        # 3. Successful submission
        submission_id = result_data['id']
        session['last_submission_id'] = submission_id
        success_message = result_data['message']

        if is_ajax:
            return jsonify({
                'success': True,
                'message': success_message,
                'submission_id': submission_id,
                'parsed': result_data.get('parsed'),
                'analysis': result_data.get('analysis'),
                'analysis_status': result_data.get('analysis_status'),
                'data': result_data
            }), 200

        # Standard form fallback
        flash(success_message, 'success')
        return redirect(url_for('analyze_view', id=submission_id))

    # -------------------------------------------------------------------------
    # Security Response Headers
    # -------------------------------------------------------------------------

    @app.after_request
    def set_security_headers(response):
        """Inject production security headers on all responses."""
        response.headers['X-Content-Type-Options'] = 'nosniff'
        response.headers['X-Frame-Options'] = 'SAMEORIGIN'
        response.headers['X-XSS-Protection'] = '1; mode=block'
        response.headers['Referrer-Policy'] = 'strict-origin-when-cross-origin'
        return response

    # -------------------------------------------------------------------------
    # Error Handlers
    # -------------------------------------------------------------------------

    @app.errorhandler(400)
    def handle_bad_request(e):
        """Handle malformed or bad requests safely."""
        is_ajax = request.headers.get('X-Requested-With') == 'XMLHttpRequest' or \
                  'application/json' in request.headers.get('Accept', '')
        msg = "The request could not be understood or was missing required parameters."
        if is_ajax:
            return jsonify({'success': False, 'message': msg, 'error': 'Bad Request'}), 400
        return render_template(
            'error.html',
            error_code=400,
            error_title="Bad Request",
            error_message=msg
        ), 400

    @app.errorhandler(404)
    def handle_not_found(e):
        """Handle resource not found."""
        is_ajax = request.headers.get('X-Requested-With') == 'XMLHttpRequest' or \
                  'application/json' in request.headers.get('Accept', '')
        msg = "The requested page, submission record, or resource does not exist."
        if is_ajax:
            return jsonify({'success': False, 'message': msg, 'error': 'Not Found'}), 404
        return render_template(
            'error.html',
            error_code=404,
            error_title="Page Not Found",
            error_message=msg
        ), 404

    @app.errorhandler(405)
    def handle_method_not_allowed(e):
        """Handle unsupported HTTP methods."""
        is_ajax = request.headers.get('X-Requested-With') == 'XMLHttpRequest' or \
                  'application/json' in request.headers.get('Accept', '')
        msg = "The requested HTTP method is not permitted on this endpoint."
        if is_ajax:
            return jsonify({'success': False, 'message': msg, 'error': 'Method Not Allowed'}), 405
        return render_template(
            'error.html',
            error_code=405,
            error_title="Method Not Allowed",
            error_message=msg
        ), 405

    @app.errorhandler(413)
    @app.errorhandler(RequestEntityTooLarge)
    def handle_file_too_large(e):
        """Handle uploads exceeding maximum allowed size."""
        max_mb = Config.MAX_CONTENT_LENGTH / (1024 * 1024)
        msg = f"The uploaded file exceeds the maximum allowed size of {max_mb:.0f} MB."
        is_ajax = request.headers.get('X-Requested-With') == 'XMLHttpRequest' or \
                  'application/json' in request.headers.get('Accept', '')
        if is_ajax:
            return jsonify({
                'success': False,
                'message': msg,
                'errors': {'file': msg}
            }), 413
        flash(msg, 'error')
        return redirect(url_for('index') + '#upload-card')

    @app.errorhandler(500)
    def handle_server_error(e):
        """Handle unexpected server errors without leaking stack traces or credentials."""
        is_ajax = request.headers.get('X-Requested-With') == 'XMLHttpRequest' or \
                  'application/json' in request.headers.get('Accept', '')
        msg = "An unexpected internal server error occurred. The issue has been securely logged."
        if is_ajax:
            return jsonify({'success': False, 'message': msg, 'error': 'Internal Server Error'}), 500
        return render_template(
            'error.html',
            error_code=500,
            error_title="Internal Server Error",
            error_message=msg
        ), 500

    @app.context_processor
    def inject_roadmap_learning_helpers():
        """Link each roadmap concept to its own Study/Practice/Quiz unit.

        Resolved by the concept's real position in its stage, so a roadmap
        concept always links to itself instead of to whatever a generic catalog
        happened to match it against.
        """
        from services.roadmap_learning.resolver import get_concept_links
        return dict(resolve_roadmap_concept=get_concept_links)

    return app

# Main entry point
app = create_app()

if __name__ == '__main__':
    # Local development server
    port = int(os.environ.get('PORT', 5000))

    # On Windows, Werkzeug sets allow_reuse_address=True by default, enabling SO_REUSEADDR.
    # In Winsock, SO_REUSEADDR allows multiple Python processes to bind to the same port
    # concurrently without error, silently routing requests to stale orphaned instances.
    # Disabling reuse address ensures single-instance exclusivity and fails fast on port conflicts.
    import sys
    if sys.platform == 'win32':
        try:
            from werkzeug.serving import BaseWSGIServer
            BaseWSGIServer.allow_reuse_address = False
        except (ImportError, AttributeError):
            pass

    print(f"\n[ResumeAI] Application starting on http://127.0.0.1:{port}")
    if Config.LLM_API_KEY:
        print(f"[ResumeAI] Mode: Phase 8 Production Verified (Provider: {Config.LLM_PROVIDER}, Model: {Config.LLM_MODEL})")
    else:
        print("[ResumeAI] Mode: Phase 8 Standby (Deterministic Local Analysis & Testing Active)")

    try:
        app.run(host='127.0.0.1', port=port, debug=Config.DEBUG)
    except OSError as err:
        if getattr(err, 'winerror', None) == 10048 or 'address already in use' in str(err).lower():
            print(f"\n[ResumeAI Error] Port {port} is already in use by another running process.")
            print(f"To clear stale instances, run:\n  powershell -Command \"Get-Process python -ErrorAction SilentlyContinue | Where-Object {{ $_.CommandLine -like '*app.py*' }} | Stop-Process -Force\"\n")
        raise

# Milestone 4.5 Active


